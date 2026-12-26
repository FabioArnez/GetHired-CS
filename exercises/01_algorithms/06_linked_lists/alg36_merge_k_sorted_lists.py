"""alg36 · Merge k Sorted Lists  (hard · 30 min)

Pattern: k-way merge with a min-heap of (value, tie-breaker, node)    Similar: LeetCode 23
Why it matters: k-way merging is how external sort, LSM-tree compaction and sharded data pipelines
combine sorted runs, and a heap of "current heads" is the standard tool. In Python it also tests a
language detail: tuples compare element by element, and nodes cannot be compared, so equal values
need a tie-breaker.

Problem
-------
`lists` is a list of k linked-list heads (any of them may be None), each list sorted in
non-decreasing order. Merge all of them into one sorted linked list by splicing the existing
nodes - do not create new value-carrying nodes (a temporary dummy node is fine) - and return
its head (None if every list is empty).

Given helpers: `ListNode(val, next=None)`, `from_list(values)`, `to_list(head)`. ListNode objects
do not support `<`, so they cannot be compared directly.

Examples
--------
    to_list(merge_k_lists([from_list([1, 4, 5]), from_list([1, 3, 4]), from_list([2, 6])]))
        ->  [1, 1, 2, 3, 4, 4, 5, 6]
    merge_k_lists([])                         ->  None
    merge_k_lists([None, None])               ->  None
    to_list(merge_k_lists([None, from_list([0])]))  ->  [0]

Constraints
-----------
0 <= k <= 10^4, total number of nodes N <= 10^5, values are arbitrary ints.

Aim for
-------
O(N log k) time, O(k) extra space. Merging the lists one after another is O(N k): say why.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(eq=False)  # eq=False: nodes compare and hash by identity, so they can go in sets and dicts
class ListNode:
    val: int
    next: ListNode | None = None

    def __repr__(self) -> str:  # short and cycle-safe: ListNode(1 -> 2 -> 3)
        vals, node = [], self
        while node is not None and len(vals) < 10:
            vals.append(repr(node.val))
            node = node.next
        return "ListNode(" + " -> ".join(vals) + (" -> ..." if node is not None else "") + ")"


def from_list(values: list[int]) -> ListNode | None:
    """Build a linked list holding `values` and return its head (None for an empty list)."""
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_list(head: ListNode | None) -> list[int]:
    """Values from head to tail. Raises ValueError instead of looping forever if there is a cycle."""
    out, seen = [], set()
    while head is not None:
        if head in seen:
            raise ValueError(f"the list has a cycle: node {head.val!r} is revisited after {len(out)} steps")
        seen.add(head)
        out.append(head.val)
        head = head.next
    return out


def merge_k_lists(lists: list[ListNode | None]) -> ListNode | None:
    # TODO: your code here
    raise NotImplementedError
