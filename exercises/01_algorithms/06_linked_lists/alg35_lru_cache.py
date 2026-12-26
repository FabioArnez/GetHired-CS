"""alg35 · LRU Cache  (medium · 35 min)

Pattern: hash map + doubly linked list with sentinel nodes           Similar: LeetCode 146
Why it matters: the classic "design a data structure" question, and a real one: LRU eviction is
used for KV/prefix caches in LLM serving, embedding and feature caches, page caches and
functools.lru_cache. It tests whether you can combine two structures so that every operation is
O(1), and whether your pointer surgery on a doubly linked list is clean.

Problem
-------
Implement `LRUCache(capacity)` holding at most `capacity` key -> value pairs:

  * `get(key) -> int`: return the value stored for key, or -1 if key is absent. A successful get
    makes key the most recently used.
  * `put(key, value) -> None`: insert or update key. The key becomes the most recently used. If
    inserting a NEW key makes the cache exceed its capacity, first evict the least recently used
    key. Updating an existing key never evicts anything.

Both operations must be O(1). Build it from a dict (key -> node) and a doubly linked list ordered
by recency; do NOT use collections.OrderedDict (that is the one-line answer the interviewer will
ask you to avoid). The node class `Node(key, val)` with `prev`/`next` pointers is given.

Examples
--------
    c = LRUCache(2)
    c.put(1, 10); c.put(2, 20)
    c.get(1)       ->  10      order (most recent first): 1, 2
    c.put(3, 30)               evicts 2, the least recently used
    c.get(2)       ->  -1
    c.put(1, 11)               update: no eviction, 1 is most recent
    c.put(4, 40)               evicts 3
    c.get(3)       ->  -1
    c.get(1)       ->  11
    c.get(4)       ->  40

Constraints
-----------
1 <= capacity <= 10^5; keys are ints; values are non-negative ints; up to 2 * 10^5 operations.

Aim for
-------
O(1) time per get/put, O(capacity) memory.
"""

from __future__ import annotations


class Node:
    """A doubly linked list node that remembers its key (needed when evicting it)."""

    __slots__ = ("key", "val", "prev", "next")

    def __init__(self, key: int = 0, val: int = 0) -> None:
        self.key = key
        self.val = val
        self.prev: Node | None = None
        self.next: Node | None = None


class LRUCache:
    def __init__(self, capacity: int) -> None:
        # TODO: your code here
        raise NotImplementedError

    def get(self, key: int) -> int:
        # TODO: your code here
        raise NotImplementedError

    def put(self, key: int, value: int) -> None:
        # TODO: your code here
        raise NotImplementedError
