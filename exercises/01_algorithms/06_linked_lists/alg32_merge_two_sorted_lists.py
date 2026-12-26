"""alg32 · Merge Two Sorted Lists  (easy · 15 min)

Pattern: dummy head + tail pointer, splice nodes                     Similar: LeetCode 21
Why it matters: the merge step of merge sort, and the building block of alg36 (k lists). The
dummy-head trick shown here removes every "is the result still empty?" special case - interviewers
notice when you reach for it without prompting.

Problem
-------
`a` and `b` are the heads of two linked lists, each sorted in non-decreasing order (either may be
None). Merge them into one sorted list by splicing the existing nodes together - do not create
new value-carrying nodes (a temporary dummy node is fine) - and return its head. Work iteratively:
the lists can hold 10^5 nodes each.

Given helpers: `ListNode(val, next=None)`, `from_list(values)`, `to_list(head)`.

Examples
--------
    to_list(merge_two_lists(from_list([1, 2, 4]), from_list([1, 3, 4])))  ->  [1, 1, 2, 3, 4, 4]
    to_list(merge_two_lists(None, from_list([0])))                        ->  [0]
    merge_two_lists(None, None)                                           ->  None

Constraints
-----------
0 <= length of each list <= 10^5, values are arbitrary ints.

Aim for
-------
O(n + m) time, O(1) extra space.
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


def merge_two_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    # TODO: your code here
    raise NotImplementedError
