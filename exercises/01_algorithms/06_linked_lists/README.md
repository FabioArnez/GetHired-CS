# 06 · Linked lists

Linked-list questions test careful pointer surgery: rewiring `next` (and `prev`) references without
losing part of the list, in O(1) extra space. There are only a handful of tools; learn them and
draw boxes and arrows for `[]`, `[1]` and `[1, 2]` before you run anything.

## The given helpers

Every exercise file defines the same helpers (they are not part of the exercise):

```python
@dataclass(eq=False)          # nodes compare and hash by IDENTITY: usable in sets and dicts
class ListNode:
    val: int
    next: ListNode | None = None

from_list([1, 2, 3])          # -> head of 1 -> 2 -> 3   (None for [])
to_list(head)                 # -> [1, 2, 3]  (raises ValueError if it finds a cycle)
```

In alg33 `from_list(values, pos)` also links the tail back to index `pos` to build a cycle. alg35
(LRU cache) uses its own doubly linked `Node(key, val)` instead. Tests usually check that you rewired
the **original nodes** rather than building new ones.

## Recognize it

- "In place", "O(1) extra space", "reverse", "merge", "reorder", "k-th from the end", "cycle",
  "middle": pointer manipulation.
- "O(1) get / put with an eviction order": hash map + doubly linked list (LRU, alg35).
- "Merge k sorted things": a heap of current heads (alg36).

## Tools

**Dummy head + tail pointer**: never special-case the first node.

```python
dummy = ListNode(0)
tail = dummy
while ...:
    tail.next = node          # append
    tail = node
return dummy.next             # also works when the result is empty
```

A dummy **in front of** an existing head (`ListNode(0, head)`) makes "delete the head" an ordinary
deletion (alg34).

**Reverse in place** (alg31): save, flip, advance.

```python
prev, cur = None, head
while cur:
    nxt = cur.next            # save the way forward
    cur.next = prev           # flip one link
    prev, cur = cur, nxt      # advance
return prev                   # new head
```

**Fast / slow pointers** (alg33): `slow` moves 1, `fast` moves 2.

```python
slow = fast = head
while fast and fast.next:     # check BOTH before jumping two steps
    slow, fast = slow.next, fast.next.next
    if slow is fast:          # identity, not ==
        ...                   # cycle; when the loop ends normally, slow is at the middle
```

**Fixed gap** (alg34): move `lead` n steps first, then move `lead` and `trail` together; when `lead`
falls off the end, `trail` is n nodes from the end (use n + 1 to stop just before the target).

**Doubly linked list with sentinels** (alg35): `head <-> ... <-> tail` with two dummy nodes, so
unlinking is always `node.prev.next, node.next.prev = node.next, node.prev`: no `None` checks.

**Heap of heads** (alg36): push `(node.val, i, node)`. The unique `i` breaks ties so Python never
compares two `ListNode` objects (which raises `TypeError`).

## Python pitfalls

- **Recursion depth**: Python's default limit is about 1000 frames. Recursive reverse/merge is elegant
  but fails on long lists; the tests use lists of 10⁵ nodes, so iterate.
- `is` versus `==`: compare nodes with `is`. Two different nodes can hold equal values.
- `heapq` compares tuples element by element: equal first elements fall through to the next one.

## Common bugs

- Overwriting `cur.next` before saving it (the rest of the list is lost).
- Dereferencing `None`: `fast.next.next` when `fast.next` is `None`.
- Leaving a stale `next` on the new tail, which creates a cycle (`to_list` will tell you).
- Returning the old `head` after it moved or was deleted: return `dummy.next` / `prev`.
- Off-by-one in the gap for "n-th from the end": simulate `[1, 2]` with `n = 2`.

## Exercises (easiest first)

| id | Problem | Level | Target |
|---|---|---|---|
| alg31 | Reverse a Linked List | easy | 15 min |
| alg32 | Merge Two Sorted Lists | easy | 15 min |
| alg33 | Linked List Cycle (Floyd) | easy | 15 min |
| alg34 | Remove the N-th Node From the End | medium | 20 min |
| alg85 | Reorder a Linked List (middle + reverse + merge) | medium | 25 min |
| alg35 | LRU Cache (dict + doubly linked list) | medium | 35 min |
| alg36 | Merge k Sorted Lists (heap) | hard | 30 min |

Start with `python gym.py start alg31`.
