"""alg31 · Reverse a Linked List  (easy · 15 min)

Pattern: three pointers (prev, cur, nxt), rewire one link per step     Similar: LeetCode 206
Why it matters: the pointer-manipulation warm-up. It shows whether you can keep an invariant over
mutable references without losing the rest of the list - the same care you need in any in-place
algorithm. Interviewers often ask for the recursive version next.

Problem
-------
`head` is the first node of a singly linked list (or None for an empty list). Reverse the list IN
PLACE - rewire the existing nodes' `next` pointers, do not create new nodes - and return the new
head (the old tail). Write it iteratively: lists can have 10^5 nodes, far deeper than Python's
default recursion limit (1000).

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds
a list and returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    to_list(reverse_list(from_list([1, 2, 3, 4, 5])))  ->  [5, 4, 3, 2, 1]
    to_list(reverse_list(from_list([1, 2])))           ->  [2, 1]
    reverse_list(None)                                 ->  None

Constraints
-----------
0 <= number of nodes <= 10^5.

Aim for
-------
O(n) time, O(1) extra space, one pass.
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


def reverse_list(head: ListNode | None) -> ListNode | None:
    # TODO: your code here
    raise NotImplementedError
