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


class KVStore:
    """In-memory str -> str store with prefix scans, TTL and nested transactions (see the module docstring)."""

    def __init__(self) -> None:
        # TODO: choose your storage (instance attributes, not class attributes). It will grow with the levels.
        raise NotImplementedError

    # ---- Level 1 ----------------------------------------------------------------------------------------

    def set(self, key: str, value: str) -> None:
        # TODO: your code here
        raise NotImplementedError

    def get(self, key: str) -> str | None:
        # TODO: your code here
        raise NotImplementedError

    def delete(self, key: str) -> bool:
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 2 ----------------------------------------------------------------------------------------

    def scan(self, prefix: str) -> list[tuple[str, str]]:
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 3 ----------------------------------------------------------------------------------------

    def set_at(self, key: str, value: str, ts: int, ttl: int | None = None) -> None:
        # TODO: your code here
        raise NotImplementedError

    def get_at(self, key: str, ts: int) -> str | None:
        # TODO: your code here
        raise NotImplementedError

    def delete_at(self, key: str, ts: int) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def scan_at(self, prefix: str, ts: int) -> list[tuple[str, str]]:
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 4 ----------------------------------------------------------------------------------------

    def begin(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def commit(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def rollback(self) -> None:
        # TODO: your code here
        raise NotImplementedError
