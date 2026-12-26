"""llink01 · Count the Drops  (easy · 8 min)

Lesson: Nodes and links: a list made of objects (learn/07_linked_lists)
Kind: complete the missing lines. The walk is set up and its test is given.

Problem
-------
`head` is the first node of a singly linked list of numbers (or None for an empty list). A drop is a node whose
value is smaller than the value of the node directly before it. Return the number of drops.

The list must be left as it is: only read it.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    count_drops(from_list([5, 3, 4, 1]))   ->  2     (3 comes after 5, and 1 comes after 4)
    count_drops(from_list([1, 2, 2, 7]))   ->  0     (equal values are not a drop)
    count_drops(from_list([9]))            ->  0     (one node has no neighbour)
    count_drops(None)                      ->  0

Aim for
-------
One walk: O(n) time, O(1) extra space. Do not copy the values into a Python list.
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "The test of the loop makes sure that `cur` and `cur.next` are both nodes. So inside the loop you may read "
    "`cur.val` and `cur.next.val`, and nothing further.",
    "Part 3: the node after `cur` is a drop when `cur.next.val < cur.val`. Add 1 to `drops` then.",
    "Part 4 is the step of every walk: `cur = cur.next`. It moves the name `cur` and changes no node.",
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


def count_drops(head: ListNode | None) -> int:
    drops = 0
    cur = head  # 1. start at the head
    while cur is not None and cur.next is not None:  # 2. stop when cur has no node after it to compare with
        # 3. use the node: if the node after cur holds a smaller value than cur, count one drop.
        # >>> SOLUTION
        if cur.next.val < cur.val:
            drops += 1
        # <<< SOLUTION
        # 4. step along the link.
        # >>> SOLUTION
        cur = cur.next
        # <<< SOLUTION
    return drops


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space.
# The twist is the test of the loop. The body reads two nodes, `cur` and `cur.next`, so the test must make sure
#   that both exist: `cur is not None and cur.next is not None` (in short: `while cur and cur.next:`). The plain
#   `while cur:` would let the last round read `None.val`.
# `cur is not None` comes first for the empty list: `and` stops at the first false part, so `cur.next` is never
#   read on `None`.
# The loop runs n - 1 times for n nodes: there are n - 1 pairs of neighbours.
# In a Python list the same walk is `for a, b in zip(nums, nums[1:])`. A linked list has no slice, so the pair
#   is the node you stand on and the one its link leads to.
# <<< HIDE
