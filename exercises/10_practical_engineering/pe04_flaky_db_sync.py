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
        self.db = db
        self.batch_size = batch_size
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.jitter = jitter
        self.sleep = sleep
        self.rng = rng if rng is not None else random.Random()
        # TODO (Level 1): state that remembers what the remote has acknowledged.
        # TODO (Level 2): validate batch_size and max_retries.

    def sync(self, records: list[Record]) -> SyncReport:
        # TODO: your code here
        raise NotImplementedError

    def backoff_delay(self, retry: int) -> float:
        # TODO: your code here
        raise NotImplementedError
