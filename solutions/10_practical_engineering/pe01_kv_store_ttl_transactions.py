"""pe01 · Key-Value Store with TTL and Transactions  (medium · 40 min)

Skills: class design for a growing spec, exact boundary semantics, tombstones, overlays    Similar: Redis SET/EXPIRE/MULTI
Why it matters: practical-engineering rounds grade clean, extensible code more than tricks. CodeSignal-style
progressive assessments (reported on Glassdoor for Mistral research-scientist candidates, and for Anthropic) grow
one class over four levels; GDM research-engineer loops report similar API-design tasks (e.g. "a basic file
system interface in Python", Glassdoor). This exact task is illustrative, not a reported question.

Problem
-------
Implement `KVStore`, an in-memory map from string keys to string values. The spec grows in four levels, as in
a CodeSignal progressive assessment: pass one level (tests named test_level<N>_...), then extend your code for
the next without breaking the earlier ones. Run a single level with:  pytest <test file> -k level1

Level 1 - basic API
    set(key, value) -> None       insert the key, or overwrite its value
    get(key) -> str | None        the value, or None if the key is absent ("" is a real value, not absent)
    delete(key) -> bool           remove the key; True if it was present, False otherwise

Level 2 - prefix scan
    scan(prefix) -> list[tuple[str, str]]
        every (key, value) whose key starts with `prefix`, sorted by key in plain string order
        ("user:10" < "user:2"). "" matches every key; a key equal to the prefix matches; no match -> [].

Level 3 - time-to-live, with explicit integer timestamps (there is no real clock anywhere)
    set_at(key, value, ts, ttl=None) -> None
    get_at(key, ts) -> str | None
    delete_at(key, ts) -> bool
    scan_at(prefix, ts) -> list[tuple[str, str]]
    * A key written by set_at(key, value, ts, ttl) expires at ts + ttl, exclusive: calls with timestamp
      t < ts + ttl see it, calls with t >= ts + ttl do not. ttl=None means it never expires.
    * Writing a key again replaces both its value and its expiry (set_at without ttl makes it permanent).
    * An expired key behaves exactly like an absent one: get_at -> None, delete_at -> False, scan_at omits
      it, and set_at simply creates it anew.
    * Timestamps never decrease across the calls made on one store.
    * The Level 1-2 methods have no notion of time: set() stores a value that never expires. Tests never
      mix untimed and timed calls on one store.

Level 4 - nested transactions
    begin() -> None       open a transaction (nested inside the current one, if any)
    commit() -> None      close the innermost transaction and keep its changes: they merge into the
                          enclosing transaction, or into the store if it was the outermost
    rollback() -> None    close the innermost transaction and discard every change made in it (including
                          changes of inner transactions that were committed into it)
    * Every read (get, scan and their _at forms) sees the changes of all open transactions.
    * Deletes are changes too: a key deleted inside a transaction stays invisible while it is open;
      rollback brings the key back, commit makes the deletion stick.
    * delete / delete_at return whether the key was visible at that moment, open transactions included.
    * Expiry is fixed when set_at runs (ts + ttl); commit does not restart the clock.
    * commit() or rollback() with no open transaction raises NoTransactionError (given below).

Examples
--------
    s = KVStore()
    s.set("user:1", "ada"); s.set("user:2", "bob"); s.set("team:1", "ml")
    s.get("user:1")                        ->  "ada"
    s.scan("user:")                        ->  [("user:1", "ada"), ("user:2", "bob")]
    s.delete("team:1"), s.delete("x")      ->  (True, False)

    t = KVStore()
    t.set_at("k", "v", 10, ttl=5)
    t.get_at("k", 14), t.get_at("k", 15)   ->  ("v", None)          # expires at 10 + 5, exclusive

    u = KVStore()
    u.set("a", "1")
    u.begin(); u.delete("a"); u.set("b", "2")
    u.get("a"), u.scan("")                 ->  (None, [("b", "2")])
    u.rollback()
    u.get("a"), u.get("b")                 ->  ("1", None)

Constraints
-----------
Keys are non-empty strings, values any strings. Timestamps are integers >= 0, ttl >= 1. At most 10^4 calls
per store and at most 50 nested transactions.

Aim for
-------
get / set / delete in O(1) outside transactions (O(depth) inside), begin and rollback in O(1), commit in
O(changes made in the closed transaction), scan in O(n + m log m) for n keys and m matches. Before coding
Level 4, say out loud how you will represent "deleted inside a transaction".
"""

from __future__ import annotations

import math


class NoTransactionError(RuntimeError):
    """Raised by commit() and rollback() when no transaction is open."""


# >>> HIDE
HINTS = [
    "Levels 1-2: a dict is enough; scan filters keys with str.startswith and sorts the pairs. Route every read "
    "and write through one private lookup helper and one private write helper now: Levels 3-4 then only "
    "change those two helpers.",
    "Level 3: store (value, expires_at) per key, with expires_at = ts + ttl, or math.inf when ttl is None. "
    "A key is alive at time t iff t < expires_at. Let set/get/delete/scan call their _at twins with a "
    "timestamp that is earlier than every expiry (-math.inf works).",
    "Level 4: keep a stack of dicts, one per open transaction, holding only the changes made inside it. "
    "A delete there must be written as a tombstone (e.g. None): the key may still live in an outer layer, so "
    "removing it from the top dict would let the old value show through. Reads walk the stack innermost -> "
    "outermost, then fall back to the committed dict; the first layer that mentions the key wins.",
    "commit: pop the top layer and replay its entries through your write helper, which now writes into the "
    "new top layer (tombstones included) or, when no transaction is left, into the committed dict (tombstone "
    "-> pop the key). rollback: just pop. scan: start from the matching committed keys, apply the layers "
    "outermost -> innermost, then drop tombstones and expired entries and sort.",
]
# <<< HIDE


class KVStore:
    """In-memory str -> str store with prefix scans, TTL and nested transactions (see the module docstring)."""

    def __init__(self) -> None:
        # >>> SOLUTION
        # Committed state: key -> (value, expires_at); expires_at = math.inf means "never expires".
        self._data: dict[str, tuple[str, float]] = {}
        # One overlay per open transaction, innermost last. An overlay holds only the changes made inside
        # that transaction; the value None is a tombstone: "deleted here, whatever the layers below say".
        self._tx: list[dict[str, tuple[str, float] | None]] = []
        # === STUB
        # # TODO: choose your storage (instance attributes, not class attributes). It will grow with the levels.
        # raise NotImplementedError
        # <<< SOLUTION
    # >>> HIDE

    def _lookup(self, key: str) -> tuple[str, float] | None:
        # The innermost layer that mentions the key wins, even when what it says is "deleted" (None).
        for layer in reversed(self._tx):
            if key in layer:
                return layer[key]
        return self._data.get(key)

    def _write(self, key: str, entry: tuple[str, float] | None) -> None:
        if self._tx:
            self._tx[-1][key] = entry  # a tombstone must be stored, not popped: it shadows outer layers
        elif entry is None:
            self._data.pop(key, None)  # outside transactions a delete really frees the key
        else:
            self._data[key] = entry

    @staticmethod
    def _alive(entry: tuple[str, float] | None, ts: float) -> bool:
        return entry is not None and ts < entry[1]  # exclusive: gone AT ts + ttl

    # Untimed calls run at t = -inf, "before any expiry", so every stored key is alive for them. This
    # gives one code path per operation: Levels 3-4 only had to change the helpers and the _at methods.
    _NO_TIME = -math.inf
    # <<< HIDE

    # ---- Level 1 ----------------------------------------------------------------------------------------

    def set(self, key: str, value: str) -> None:
        # >>> SOLUTION
        self._write(key, (value, math.inf))
        # <<< SOLUTION

    def get(self, key: str) -> str | None:
        # >>> SOLUTION
        return self.get_at(key, self._NO_TIME)
        # <<< SOLUTION

    def delete(self, key: str) -> bool:
        # >>> SOLUTION
        return self.delete_at(key, self._NO_TIME)
        # <<< SOLUTION

    # ---- Level 2 ----------------------------------------------------------------------------------------

    def scan(self, prefix: str) -> list[tuple[str, str]]:
        # >>> SOLUTION
        return self.scan_at(prefix, self._NO_TIME)
        # <<< SOLUTION

    # ---- Level 3 ----------------------------------------------------------------------------------------

    def set_at(self, key: str, value: str, ts: int, ttl: int | None = None) -> None:
        # >>> SOLUTION
        # Store the absolute expiry time, not the ttl: it makes every later check a single comparison and
        # means commit (Level 4) cannot accidentally restart the clock.
        self._write(key, (value, math.inf if ttl is None else ts + ttl))
        # <<< SOLUTION

    def get_at(self, key: str, ts: int) -> str | None:
        # >>> SOLUTION
        entry = self._lookup(key)
        return entry[0] if self._alive(entry, ts) else None  # `if entry` would be wrong for value ""
        # <<< SOLUTION

    def delete_at(self, key: str, ts: int) -> bool:
        # >>> SOLUTION
        if not self._alive(self._lookup(key), ts):
            return False  # absent, expired, or already deleted in an open transaction
        self._write(key, None)
        return True
        # <<< SOLUTION

    def scan_at(self, prefix: str, ts: int) -> list[tuple[str, str]]:
        # >>> SOLUTION
        view = {k: e for k, e in self._data.items() if k.startswith(prefix)}
        for layer in self._tx:  # outermost first, so inner layers overwrite outer ones
            for k, e in layer.items():
                if k.startswith(prefix):
                    view[k] = e  # may be a tombstone; filtered below
        # Keys are unique, so sorting the (key, value) tuples sorts by key.
        return sorted((k, e[0]) for k, e in view.items() if self._alive(e, ts))
        # <<< SOLUTION

    # ---- Level 4 ----------------------------------------------------------------------------------------

    def begin(self) -> None:
        # >>> SOLUTION
        self._tx.append({})
        # <<< SOLUTION

    def commit(self) -> None:
        # >>> SOLUTION
        if not self._tx:
            raise NoTransactionError("commit() with no open transaction")
        top = self._tx.pop()
        for key, entry in top.items():
            # _write now targets the enclosing overlay (tombstones travel up, still shadowing the base)
            # or, if that was the outermost transaction, the committed dict (tombstones delete for real).
            self._write(key, entry)
        # <<< SOLUTION

    def rollback(self) -> None:
        # >>> SOLUTION
        if not self._tx:
            raise NoTransactionError("rollback() with no open transaction")
        self._tx.pop()  # the overlay held every change made in it; dropping it undoes them all
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity (n keys committed, d open transactions, c changes in the closing transaction, m scan matches,
# L = total entries across all overlays):
#   set / get / delete (+ _at)   O(1) outside transactions, O(d) inside (walk the overlays)
#   scan / scan_at               O(n + L + m log m): filter everything, then sort the matches
#   begin / rollback             O(1): push / pop an empty dict
#   commit                       O(c): replay the closed overlay into its parent (or into the base)
#   memory                       O(n + L); expired keys are never purged here (see follow-ups)
#
# Design choices worth saying out loud:
#   * Store the absolute expiry ts + ttl, not the ttl. Each check is one comparison, overwriting replaces
#     it, and commit cannot "restart the clock". math.inf for "never" removes an if-branch.
#   * Exclusive boundary: alive iff ts < expires_at. At ts == expires_at the key is gone. Off-by-one here
#     (<=) is the classic Level 3 bug; the tests probe exactly ts + ttl - 1 and ts + ttl.
#   * Level 4 as overlays + tombstones. A delete inside a transaction cannot pop the key from anything:
#     the key may live in the base or an outer overlay and would "show through" again. Writing None into
#     the top overlay records "deleted here". Lookup stops at the first layer that mentions the key, even
#     when that says None. Forgetting either half is the most common Level 4 bug.
#   * Two alternatives, and when to prefer them:
#       - Snapshot: begin() copies the whole dict (O(n) per begin), rollback restores the copy. Simplest,
#         fine for tiny stores; the tests use it as the reference model.
#       - Undo log: write straight into the base and record the previous entry (or "absent") per key the
#         first time a transaction touches it; rollback replays the log in reverse, commit appends the
#         child's log to the parent's (or drops it). Reads become O(1) regardless of depth, rollback costs
#         O(c). This is how most databases do it; overlays make rollback O(1) instead.
#   * Level 1-2 methods delegate to the timed ones at ts = -inf (earlier than any expiry): one code path per op,
#     so Levels 3-4 fix everything at once. Refactoring toward that at the start of Level 3 is the move
#     CodeSignal-style rounds reward; copy-pasting a timed variant of every method is what they penalise.
#   * Instance attributes in __init__, never `_data = {}` at class level (shared by every store).
#
# Pitfalls the tests catch: `if value:` treating "" as absent; <= instead of < at the expiry boundary;
#   overwrite keeping the old ttl; delete_at returning True for an expired key; scan returning insertion
#   order or including tombstoned/expired keys; rollback not restoring a deleted key; a tombstone in an
#   outer transaction ignored by lookups in an inner one; commit of an inner transaction writing to the
#   base instead of its parent (the outer rollback must still undo it).
#
# How would you persist it? (a standard follow-up)
#   * Write-ahead log (WAL): before applying a change in memory, append a record to an append-only file,
#     e.g. SET <key> <value> <expires_at> or DEL <key>, each with a length prefix and a CRC32 checksum.
#     fsync before acknowledging the client (or batch several writes per fsync: "group commit").
#   * Log absolute expiry times, never ttl, so replay after a restart gives the same state.
#   * Transactions: buffer the changes and write ONE record (a batch) on the outermost commit, so a crash
#     mid-transaction leaves nothing half-applied; rollback writes nothing.
#   * Recovery: load the latest snapshot, replay the log after it; a torn record at the tail fails its
#     checksum and is truncated. Checkpointing: periodically write a snapshot (to a temp file, fsync,
#     atomic rename) and truncate the log. Redis AOF + RDB, SQLite WAL and the LSM-tree memtable + WAL of
#     LevelDB/RocksDB are this idea (LSM trees also give sorted, prefix-friendly on-disk files).
#
# Follow-ups interviewers ask next:
#   * "Scan is O(n). Make it faster." Keep keys in sorted order (a sorted list + bisect for the first key
#     >= prefix, or sortedcontainers.SortedDict, or a trie; see alg78) -> O(log n + m) per scan, at the
#     cost of O(n) or O(log n) inserts. With overlays you merge a few small sorted streams.
#   * "Expired keys are never freed." Lazy expiry (drop on access) plus an active sweep: a min-heap of
#     (expires_at, key) popped while expires_at <= now, skipping stale heap entries whose stored expiry no
#     longer matches. Redis does both (lazy + periodic random sampling).
#   * "Timestamps may arrive out of order / give me the value at an old timestamp." Keep a per-key list
#     of (ts, value, expires_at) versions and binary-search it (LeetCode 981 style).
#   * "Make it thread-safe." One threading.Lock around every public method is correct and simple; a
#     readers-writer lock helps read-heavy loads. Per-client transactions need isolation: each client gets
#     its own overlay stack and commit checks for conflicts (optimistic concurrency / MVCC).
#   * "Add a context manager": `with store.transaction(): ...` calls begin(), commit() on normal exit and
#     rollback() when an exception escapes. Related: alg35 (LRU cache, another class-design classic).
# <<< HIDE
