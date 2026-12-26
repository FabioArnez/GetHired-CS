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

# >>> HIDE
HINTS = [
    "To insert a node you change the `next` of the node BEFORE the place. So walk with a name `prev` and look "
    "at `prev.next`: stop when `prev.next` is None or holds a value that is not smaller than x.",
    "The new node may have to go in front of the first node, or into an empty list. Start with "
    "`dummy = ListNode(0, head)` and `prev = dummy`, and neither is a special case.",
    "The insertion is two links, in this order: `new.next = prev.next`, then `prev.next = new`.",
    "Return `dummy.next`, not `head`: when x is the smallest value, the first node is the new one.",
]
# <<< HIDE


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
    # >>> SOLUTION
    dummy = ListNode(0, head)  # a node in front: "before the first node" is then an ordinary place
    prev = dummy  # stand one node early
    while prev.next is not None and prev.next.val < x:  # step past every node that must stay in front of x
        prev = prev.next
    new = ListNode(x)
    new.next = prev.next  # point the new node first ...
    prev.next = new  # ... then turn the old link
    return dummy.next
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time for the walk, O(1) for the insertion itself, O(1) extra space.
# The twist: the place is found by looking at `prev.next`, never at `prev`. A walk that stops ON the first node
#   with a value >= x has gone one node too far: the link that must change belongs to the node before it, and a
#   singly linked list cannot go back.
# `prev.next is not None` comes first in the test, so `prev.next.val` is never read on None. It also covers
#   "x is larger than everything": the walk ends on the last node and the new node is hung behind it.
# Without the dummy you need `if head is None or x <= head.val: return ListNode(x, head)` in front of the loop.
# The two links can be written as one line, `prev.next = ListNode(x, prev.next)`: Python builds the new node,
#   with its `next` already set, before it changes `prev.next`.
# Follow-up: sort a whole linked list by inserting its nodes one by one into a sorted result. That is insertion
#   sort, O(n^2), because every insertion walks from the front again.
# A Python list finds the place faster (binary search, O(log n)) and then pays O(n) to move the values. The
#   linked list pays O(n) to find the place and O(1) to insert. Neither gets below O(n).
# <<< HIDE
