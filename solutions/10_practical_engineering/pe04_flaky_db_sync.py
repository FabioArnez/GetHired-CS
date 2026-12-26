"""pe04 · Syncing to a Flaky Remote Database  (medium · 35 min)

Skills: batching, retries with exponential backoff + jitter, idempotency keys, exactly-once
effects, injectable time                    Similar: AWS "Exponential Backoff and Jitter"; Stripe idempotency keys
Why it matters: one candidate report of a Google DeepMind robotics research-engineer loop
(Glassdoor) mentions a Python round on "implementing syncing to a mock database"; the same
retry/idempotency reasoning is a staple of practical-engineering and CodeSignal-style
progressive rounds. Robots and training jobs push logs and checkpoints over flaky links, and
"a timeout does not mean the write failed" is the insight interviewers listen for.

Problem
-------
Local data is a list of `Record(id: str, payload: Any, version: int)` (ids are unique within
a list; the version goes up whenever the payload changes). The remote is `MockDB` (given
below), which fails on purpose. Implement:

    SyncClient(db, *, batch_size=50, max_retries=3, base_delay=0.1, max_delay=5.0,
               jitter=0.5, sleep=time.sleep, rng=None)
    client.sync(records) -> SyncReport(pushed=[ids...], failed=[ids...])
    client.backoff_delay(retry: int) -> float

`sleep` and `rng` (a `random.Random`; make one if None) are injected so tests never wait and
are reproducible: always call `self.sleep(...)`, never `time.sleep`, and draw randomness only
from `self.rng`. The levels build on each other; the tests are grouped the same way
(`pytest -k level1`, ...).

Level 1 - push only what changed.
    `sync` writes every record whose version is newer than the last version the remote
    ACKNOWLEDGED for that id (ids never acknowledged are always written) and skips the rest
    without any call. It returns a SyncReport whose `pushed` lists the ids acknowledged by
    this call. Every write needs a non-empty string `idempotency_key` that is never reused
    for a different write; at this level a fresh uuid4() per call is fine (Level 4 will
    make you think harder).
Level 2 - batch.
    Write the changed records with `db.batch_upsert`, in input order, in consecutive chunks
    of at most `batch_size` records: k changed records cost ceil(k / batch_size) calls.
    The constructor raises ValueError if batch_size < 1 or max_retries < 0.
Level 3 - retry with exponential backoff and jitter.
    If a call raises `TransientError`, retry the same batch, at most `max_retries` more
    times. Before retry r (r = 1, 2, ...) call `self.sleep(self.backoff_delay(r))`, where

        backoff_delay(r) = min(max_delay, base_delay * 2 ** (r - 1)) * (1 - jitter * rng.random())

    jitter=0 gives the plain schedule 0.1, 0.2, 0.4, ...; jitter=1 is "full jitter". Never
    sleep before the first attempt or after the last. If all 1 + max_retries attempts fail,
    give up on that batch: put its ids in `failed`, leave them unacknowledged (so the next
    sync tries again) and carry on with the next batch. Any exception other than
    TransientError is a bug, not a blip: let it propagate immediately, without retrying.
Level 4 - exactly once.
    A TransientError does NOT mean the write did not happen: the mock sometimes applies a
    batch and then loses the response. Make sure the remote applies each (id, version) at
    most once: across retries, across later sync() calls, and even when a brand-new
    SyncClient (say, after a restart, with no memory of what was acknowledged) resends the
    same records. The DB deduplicates by idempotency key; choose your keys accordingly.
    `db.log` lists every applied write; the tests check it has no duplicates.

Examples
--------
    db = MockDB(script=["fail", "ok"])
    sleeps = []
    c = SyncClient(db, batch_size=2, jitter=0.0, sleep=sleeps.append)
    recs = [Record("a", {"x": 1}, 1), Record("b", {"x": 2}, 1), Record("c", {"x": 3}, 1)]
    c.sync(recs)  ->  SyncReport(pushed=['a', 'b', 'c'], failed=[])
    db.calls      ->  [('batch_upsert', ['a', 'b']), ('batch_upsert', ['a', 'b']),
                       ('batch_upsert', ['c'])]
    sleeps        ->  [0.1]
    c.sync(recs)  ->  SyncReport(pushed=[], failed=[])      # nothing changed: no calls

Aim for
-------
Small, readable methods; O(k) work per sync for k records. Say out loud why retries without
idempotency keys are dangerous, and why the backoff needs jitter.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Any, Callable, NamedTuple

# >>> HIDE
HINTS = [
    "Level 1: keep a dict id -> last acknowledged version, and update it ONLY after a call "
    "returns normally. A record needs writing if its id is missing or its version is larger.",
    "Level 2-3: filter first, then walk the changed list in slices of batch_size. Wrap one "
    "batch in a loop over attempts 0..max_retries; sleep(backoff_delay(attempt)) before every "
    "attempt except the first; `except TransientError` only.",
    "Level 4: a retry must be recognisable as the SAME write. Build the key from what defines "
    "the write, not from when you send it: f'{id}@{version}' is stable across retries, syncs "
    "and restarts, while uuid4() per attempt, per sync or per client is not.",
]
# <<< HIDE


class Record(NamedTuple):
    """Given. One local row. Tuples unpack too: `id_, payload, version = record`."""

    id: str
    payload: Any
    version: int


@dataclass
class SyncReport:
    """Given. What one sync() call achieved."""

    pushed: list[str] = field(default_factory=list)  # ids acknowledged by the remote in this call
    failed: list[str] = field(default_factory=list)  # ids given up on after max_retries


class TransientError(Exception):
    """Given. A retryable failure (timeout, dropped connection, HTTP 503). The write may or
    may not have been applied: the client cannot tell which."""


class MockDB:
    """Given. A remote key-value table that is flaky on purpose.

    Every call (successful or not) is logged in `calls` as (method, [ids]). The whole call
    is atomic and draws ONE outcome:
        "fail"  -> raises TransientError, nothing applied (request lost on the way in)
        "lost"  -> applies the writes, THEN raises TransientError (response lost on the way back)
        "ok"    -> applies the writes and returns None
    Outcomes come from `script` (one per call) while it lasts, then at random from a seeded
    RNG: "fail" with probability fail_rate, "lost" with probability lost_rate, else "ok".

    Idempotency: a write whose idempotency_key was already applied is acknowledged again but
    NOT applied a second time. Reusing a key for a different (id, version) is a ValueError,
    as is a missing or empty key.

    State you may inspect:
        rows:  id -> (payload, version)     the current remote table (last write wins)
        log:   [(id, version), ...]         every write actually applied, in order
        calls: [(method, [ids]), ...]       every call received, including failed ones
    """

    def __init__(
        self,
        fail_rate: float = 0.0,
        lost_rate: float = 0.0,
        seed: int = 0,
        script: list[str] | tuple[str, ...] = (),
    ) -> None:
        if fail_rate < 0 or lost_rate < 0 or fail_rate + lost_rate > 1:
            raise ValueError("need fail_rate, lost_rate >= 0 and fail_rate + lost_rate <= 1")
        self.fail_rate, self.lost_rate = fail_rate, lost_rate
        self._rng = random.Random(seed)
        self._script = list(script)
        self._applied_keys: dict[str, tuple[str, int]] = {}  # key -> (id, version) it applied
        self.rows: dict[str, tuple[Any, int]] = {}
        self.log: list[tuple[str, int]] = []
        self.calls: list[tuple[str, list[str]]] = []

    def upsert(self, id: str, payload: Any, version: int, idempotency_key: str) -> None:
        """Write one record."""
        self._call("upsert", [(id, payload, version, idempotency_key)])

    def batch_upsert(self, items: list[tuple[str, Any, int, str]]) -> None:
        """Write several records atomically; items are (id, payload, version, idempotency_key)."""
        self._call("batch_upsert", list(items))

    def _next_outcome(self) -> str:
        if self._script:
            return self._script.pop(0)
        u = self._rng.random()
        if u < self.fail_rate:
            return "fail"
        return "lost" if u < self.fail_rate + self.lost_rate else "ok"

    def _call(self, method: str, items: list[tuple[str, Any, int, str]]) -> None:
        self.calls.append((method, [item[0] for item in items]))
        for id_, _, version, key in items:
            if not isinstance(key, str) or not key:
                raise ValueError(f"write of {id_!r} has no idempotency_key (got {key!r})")
            previous = self._applied_keys.get(key)
            if previous is not None and previous != (id_, version):
                raise ValueError(
                    f"idempotency_key {key!r} was already used for {previous}, "
                    f"now sent for {(id_, version)}"
                )
        outcome = self._next_outcome()
        if outcome == "fail":
            raise TransientError("timeout: no response from server")
        for id_, payload, version, key in items:
            if key in self._applied_keys:
                continue  # duplicate delivery: acknowledge, do not apply again
            self._applied_keys[key] = (id_, version)
            self.rows[id_] = (payload, version)
            self.log.append((id_, version))
        if outcome == "lost":
            raise TransientError("timeout: no response from server")  # same message on purpose


class SyncClient:
    def __init__(
        self,
        db: MockDB,
        *,
        batch_size: int = 50,
        max_retries: int = 3,
        base_delay: float = 0.1,
        max_delay: float = 5.0,
        jitter: float = 0.5,
        sleep: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        # >>> SOLUTION
        if batch_size < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")
        if max_retries < 0:
            raise ValueError(f"max_retries must be >= 0, got {max_retries}")
        self.db = db
        self.batch_size = batch_size
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.jitter = jitter
        self.sleep = sleep
        self.rng = rng if rng is not None else random.Random()
        # id -> version the remote has ACKNOWLEDGED. Updated only after a call returns normally:
        # after a TransientError we do not know, so we must assume "not written".
        self._acked: dict[str, int] = {}
        # === STUB
        # self.db = db
        # self.batch_size = batch_size
        # self.max_retries = max_retries
        # self.base_delay = base_delay
        # self.max_delay = max_delay
        # self.jitter = jitter
        # self.sleep = sleep
        # self.rng = rng if rng is not None else random.Random()
        # # TODO (Level 1): state that remembers what the remote has acknowledged.
        # # TODO (Level 2): validate batch_size and max_retries.
        # <<< SOLUTION

    def sync(self, records: list[Record]) -> SyncReport:
        # >>> SOLUTION
        changed = [
            r for r in records if r.id not in self._acked or r.version > self._acked[r.id]
        ]
        report = SyncReport()
        for start in range(0, len(changed), self.batch_size):
            batch = changed[start : start + self.batch_size]
            if self._push_batch(batch):
                for r in batch:
                    self._acked[r.id] = r.version
                report.pushed.extend(r.id for r in batch)
            else:
                report.failed.extend(r.id for r in batch)  # not acked: retried by the next sync
        return report
        # <<< SOLUTION

    def backoff_delay(self, retry: int) -> float:
        # >>> SOLUTION
        # Cap the exponent too: 2.0 ** 2000 overflows long before min() could help.
        base = min(self.max_delay, self.base_delay * 2.0 ** min(retry - 1, 60))
        return base * (1.0 - self.jitter * self.rng.random())
        # <<< SOLUTION

    # >>> HIDE
    @staticmethod
    def _key(r: Record) -> str:
        # The key names the WRITE (this id at this version), not the attempt. It is identical
        # on every retry, every later sync and after a restart, so the DB can deduplicate.
        # The version is an int, so splitting at the last "@" is unambiguous.
        return f"{r.id}@{r.version}"

    def _push_batch(self, batch: list[Record]) -> bool:
        """Try one batch up to 1 + max_retries times. True iff the remote acknowledged it."""
        items = [(r.id, r.payload, r.version, self._key(r)) for r in batch]
        for attempt in range(self.max_retries + 1):
            if attempt > 0:
                self.sleep(self.backoff_delay(attempt))  # never before the first attempt
            try:
                self.db.batch_upsert(items)
                return True
            except TransientError:
                continue  # anything else propagates: retrying a bug only hides it
        return False  # no sleep after the last failure: nobody is waiting for it
    # <<< HIDE


# >>> HIDE
# Notes
# -----
# Complexity: O(k) per sync for k records, ceil(changed / batch_size) calls when nothing fails,
#   at most (1 + max_retries) times that when everything fails.
#
# The one idea: after a timeout the client cannot know whether the write happened. So either
#   (a) never retry (at-most-once: you lose data), or (b) retry (at-least-once: you may
#   duplicate). Exactly-once EFFECTS = at-least-once delivery + idempotent application. The
#   idempotency key is how the server recognises "I have seen this write". It must be a
#   function of the write itself (id, version), so it survives retries, later syncs and
#   client restarts. Keys from uuid4() per attempt deduplicate nothing; per sync() or per
#   client they break as soon as a batch is given up on and re-sent later.
#
# Common bugs:
#   * Marking records as synced BEFORE the call returns (or after a TransientError): a
#     "fail" outcome then loses the write forever, because the next sync thinks it is done.
#   * `except Exception:` around the call: a ValueError from bad input gets retried with
#     sleeps and then silently reported as "failed" instead of crashing loudly.
#   * Sleeping after the final attempt, or before the first: wasted latency.
#   * Using time.sleep / random.random directly: tests either wait for real or become
#     non-reproducible. Injecting `sleep` and `rng` (and a clock, if you need deadlines) is
#     the standard fix; say so in the interview.
#   * key = id: version 2 of a record looks like a duplicate of version 1 and is dropped
#     (this mock raises ValueError instead, to make the bug visible).
#
# Why jitter: if 1000 robots lose the link at the same moment, plain exponential backoff makes
#   them all retry at 0.1 s, 0.2 s, 0.4 s ... in lockstep, hammering the recovering server
#   (the "thundering herd"). Randomising each delay spreads the load. Full jitter
#   (uniform(0, cap)) gives the lowest total load; "equal jitter" (cap/2 + uniform(0, cap/2))
#   keeps a minimum wait. Always cap the delay (and the exponent).
#
# Follow-ups interviewers ask:
#   * "The batch partially fails?" Real stores often apply batches item by item and return
#     per-item statuses; then retry only the failed items (and keep batching them).
#     Idempotency keys make re-sending the whole batch harmless anyway.
#   * "Two clients write the same id?" Last-write-wins can go backwards in time. Use
#     conditional writes (write only if remote version < mine; compare-and-set / ETags) or a
#     server-assigned version, and decide who wins on conflict.
#   * "Keys are kept forever?" Servers expire them (Stripe: 24 h). Our key includes the
#     version, so a late duplicate of an old version is harmless only if the server also
#     rejects stale versions: another argument for conditional writes.
#   * "Make it concurrent / add a deadline." Push batches from a small thread pool
#     (bounded concurrency, ordering per id preserved), add an overall time budget using an
#     injected clock, and a circuit breaker that stops trying when the error rate stays high.
#   * "Where does acknowledged state live after a crash?" Persist the acked-versions map
#     (or read remote versions at start-up); with idempotent keys, resending is safe anyway.
#
# Related: the other 10_practical_engineering exercises (injected clocks, progressive levels).
# <<< HIDE
