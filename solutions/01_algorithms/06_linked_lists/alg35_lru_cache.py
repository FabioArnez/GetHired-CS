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

Both operations must be O(1). Build it from a {{dict (key -> node) and a doubly linked list ordered
by recency; do NOT use collections.OrderedDict (that is the one-line answer the interviewer will
ask you to avoid). The node class `Node(key, val)` with `prev`/`next` pointers is given. :: hash map (key -> node) and a doubly linked list
ordered by recency.}}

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


# >>> HIDE
HINTS = [
    "A {{dict :: hash map}} gives O(1) lookup but no order; a list gives order but O(n) removal from "
    "the middle. A doubly linked list removes any node in O(1) if you already hold a pointer to it - "
    "and the {{dict :: hash map}} can hold that pointer.",
    "Keep {{dict key -> Node :: an unordered_map from key to node :: a HashMap from key to the "
    "node's index in a Vec of nodes}}, and a list ordered by recency: most recent at the front, "
    "least recent at the back. get = look up + move the node to the front. put = update-and-move, or "
    "insert at the front and evict the back node when over capacity (delete its key from the "
    "{{dict :: map}} too - that is why nodes store keys).",
    "Two sentinel nodes, head and tail (head.next is the most recent, tail.prev the least recent), "
    "remove every check for {{None :: null :: a missing neighbour}}. Write two helpers: "
    "_unlink(node) and _push_front(node); get and put become a few lines each.",
]
# <<< HIDE


class LRUCache:
    def __init__(self, capacity: int) -> None:
        # >>> SOLUTION
        self.capacity = capacity
        self.nodes: dict[int, Node] = {}  # key -> its node in the recency list
        # Sentinels: head.next is the most recently used node, tail.prev the least recently used.
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head
        # <<< SOLUTION

    # >>> HIDE
    def _unlink(self, node: Node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev  # sentinels: neighbours always exist

    def _push_front(self, node: Node) -> None:
        first = self.head.next
        node.prev, node.next = self.head, first
        self.head.next = first.prev = node

    # <<< HIDE
    def get(self, key: int) -> int:
        # >>> SOLUTION
        node = self.nodes.get(key)
        if node is None:
            return -1
        self._unlink(node)  # a successful get makes the key the most recent
        self._push_front(node)
        return node.val
        # <<< SOLUTION

    def put(self, key: int, value: int) -> None:
        # >>> SOLUTION
        node = self.nodes.get(key)
        if node is not None:  # update: move to front, never evict
            node.val = value
            self._unlink(node)
            self._push_front(node)
            return
        if len(self.nodes) == self.capacity:  # full: evict the least recently used first
            lru = self.tail.prev
            self._unlink(lru)
            del self.nodes[lru.key]  # this is why nodes store their key
        node = Node(key, value)
        self.nodes[key] = node
        self._push_front(node)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(1) per get/put (dict operations + a constant number of pointer updates), O(capacity)
#   memory.
# Why doubly linked: removing a node from the middle needs its predecessor; with prev pointers you
#   have it in O(1). Why store the key in the node: on eviction you only have the tail node and must
#   delete its dict entry.
# Why sentinels: with head/tail dummies every real node has both neighbours, so _unlink/_push_front
#   have no `if node is self.first` branches - the classic source of bugs here.
# The one-liner the interviewer does not want (but you should mention):
#     from collections import OrderedDict
#     get: if key in od: od.move_to_end(key); return od[key]
#     put: od[key] = value; od.move_to_end(key); if len(od) > cap: od.popitem(last=False)
#   (A plain dict also keeps insertion order in Python 3.7+, so "pop then reinsert" + next(iter(d))
#   works too.) OrderedDict is itself a dict + doubly linked list under the hood.
# Common bugs:
#   * Evicting on an update of an existing key (capacity check must only apply to NEW keys).
#   * Off-by-one in the capacity check: evict when len == capacity BEFORE inserting a new key, or when
#     len > capacity AFTER inserting it. Mixing the two evicts one key too many (capacity 1 exposes it:
#     the cache ends up empty).
#   * Forgetting to delete the evicted key from the dict (the dict grows, get returns stale nodes).
#   * get() not refreshing recency.
# Follow-ups interviewers ask:
#   * Thread safety?  One lock around get/put (or sharded caches with a lock per shard).
#   * LFU cache (LeetCode 460)?  dict key -> node plus dict freq -> doubly linked list, and min_freq.
#   * TTL expiry?  Store timestamps; evict lazily on access or keep a heap by expiry time.
#   * Why LRU for a KV/prefix cache?  Recent prefixes are the ones likely to be reused; production
#     systems add reference counts so blocks in use are never evicted.
# Related: alg31/alg32 (pointer rewiring), alg20 (augmenting a structure for O(1) queries).
# <<< HIDE
