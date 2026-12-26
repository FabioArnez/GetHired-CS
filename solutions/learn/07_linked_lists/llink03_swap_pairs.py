"""llink03 · Swap Neighbours in Pairs  (easy · 10 min)

Lesson: Rewiring: change the links without losing the list (learn/07_linked_lists)
Kind: complete the missing lines. The dummy, the loop and the names for the two nodes of a pair are given.

Problem
-------
`head` is the first node of a singly linked list (or None for an empty list). Swap the first node with the
second, the third with the fourth, and so on. If the number of nodes is odd, the last node stays where it is.
Return the first node of the result.

Swap the NODES by changing links. Do not change any `val` and do not make new nodes (the dummy is the one
exception).

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    to_list(swap_pairs(from_list([1, 2, 3, 4])))      ->  [2, 1, 4, 3]
    to_list(swap_pairs(from_list([1, 2, 3, 4, 5])))   ->  [2, 1, 4, 3, 5]
    to_list(swap_pairs(from_list([7])))               ->  [7]
    swap_pairs(None)                                  ->  None

Aim for
-------
One walk: O(n) time, O(1) extra space. Three links change for every pair.

Similar: LeetCode 24
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Draw one pair before and after: prev -> first -> second -> rest must become prev -> second -> first -> rest. "
    "Three nodes get a new `next`: prev, first and second.",
    "`first` and `second` have names, so neither can be lost. The only node without a name is the rest of the "
    "list, and the only way to it is `second.next`. Read that link before you overwrite it.",
    "A safe order: `first.next = second.next`, then `second.next = first`, then `prev.next = second`.",
    "The step: after the swap, `first` is the second node of the pair, which makes it the node before the next "
    "pair. So `prev = first`.",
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


def swap_pairs(head: ListNode | None) -> ListNode | None:
    dummy = ListNode(0, head)  # 1. put a dummy in front: the first pair is then a pair like any other
    prev = dummy  # 2. stand one node early: prev is the node before the pair
    while prev.next is not None and prev.next.next is not None:  # is there a whole pair behind prev?
        first = prev.next
        second = first.next
        # 3. rewire: prev -> first -> second -> rest   must become   prev -> second -> first -> rest.
        #    Three links change. Choose an order in which the rest of the list is never cut off.
        # >>> SOLUTION
        first.next = second.next  # save the rest: it now hangs behind `first`
        second.next = first
        prev.next = second
        # <<< SOLUTION
        # ... then step: move prev onto the node that now stands before the next pair.
        # >>> SOLUTION
        prev = first
        # <<< SOLUTION
    return dummy.next  # 4. the first real node, whichever it is now


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space.
# The twist: three links per round, where the lesson's examples had one or two. The rule is the same. The only
#   node without a name is the rest of the list behind `second`, so `second.next` must be read (line 1 of the
#   three) before it is overwritten (line 2).
# Wrong order, `second.next = first` first: then `first.next = second.next` ties `first` to itself. The rest
#   of the list is lost and to_list reports a cycle.
# `prev.next = second` may stand anywhere among the three lines, because `first` and `second` have names.
# The dummy makes `return dummy.next` right in every case: for a list of two or more nodes the first node of the
#   result is the old second node, and for a shorter list it is the old head (or None).
# After the swap the pair reads second -> first, so the node before the next pair is `first`. Stepping with
#   `prev = prev.next` would land on `second`, in the middle of the pair that was swapped a moment ago.
# Swapping the values (`first.val, second.val = second.val, first.val`) gives the same to_list output, but it
#   is not what was asked: other code may hold names for these nodes and expects each to keep its value.
# <<< HIDE
