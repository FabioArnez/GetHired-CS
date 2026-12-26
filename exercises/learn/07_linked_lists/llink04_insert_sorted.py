"""llink04 · Insert Into a Sorted List  (easy · 15 min)

Lesson: Rewiring: change the links without losing the list (learn/07_linked_lists)
Kind: write it yourself.

Problem
-------
`head` is the first node of a singly linked list whose values are sorted from small to large (equal values may
occur), or None for an empty list. Put one new node with the value `x` into the list so that it is still
sorted, and return the first node of the result.

The nodes that are already in the list stay the same objects in the same order: change links, and make exactly
one new node. If `x` is already in the list, the new node may go before or after the nodes with that value.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    to_list(insert_sorted(from_list([2, 5, 8]), 6))   ->  [2, 5, 6, 8]
    to_list(insert_sorted(from_list([2, 5, 8]), 1))   ->  [1, 2, 5, 8]     (the new node is the first node)
    to_list(insert_sorted(from_list([2, 5, 8]), 9))   ->  [2, 5, 8, 9]     (the new node is the last node)
    to_list(insert_sorted(from_list([4, 4]), 4))      ->  [4, 4, 4]
    to_list(insert_sorted(None, 3))                   ->  [3]

Constraints
-----------
0 <= number of nodes <= 10^5. Values are integers and may be negative.

Aim for
-------
One walk, O(n) time, O(1) extra space, and no separate code for "in front of the first node" or "into an empty
list".

Similar: the insertion step of LeetCode 147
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


def insert_sorted(head: ListNode | None, x: int) -> ListNode | None:
    # TODO: your code here
    raise NotImplementedError
