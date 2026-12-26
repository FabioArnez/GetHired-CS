"""lrust08 · Drop the First Nodes  (easy · 12 min)

Lesson: Nodes: Box, Rc and RefCell (learn/00r_how_rust_runs)
Kind: write it yourself.

Problem
-------
Remove the first `k` nodes of a linked list and return the first node of what is left. If the list has k nodes or
fewer, nothing is left: return None.

Given helpers: `ListNode(val, next=None)`; `from_list(values)` builds a list and returns its first node;
`to_list(head)` returns the values of a list.

Examples
--------
    drop_first(from_list([5, 6, 7, 8]), 2)   ->  the list 7, 8
    drop_first(from_list([5, 6]), 0)         ->  the list 5, 6
    drop_first(from_list([5, 6]), 9)         ->  None

Constraints
-----------
0 <= number of nodes <= 10^4, 0 <= k <= 10^9.

Aim for
-------
O(min(n, k)) time, O(1) extra space. Do not build new nodes.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The function owns the list. Each round, `head` becomes the `next` of the node it owned.",
    "Stop as soon as there is no node: k can be far larger than the list.",
    "`match head { Some(node) => head = node.next, None => break }`, k times.",
]
# <<< HIDE


from dataclasses import dataclass


@dataclass(eq=False)
class ListNode:
    val: int
    next: ListNode | None = None


def from_list(values: list[int]) -> ListNode | None:
    """Build a linked list that holds `values` and return its first node (None for an empty list)."""
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_list(head: ListNode | None) -> list[int]:
    """The values from the first node to the last."""
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
    return out


def drop_first(head: ListNode | None, k: int) -> ListNode | None:
    # >>> SOLUTION
    while head is not None and k > 0:
        head = head.next
        k -= 1
    return head
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(min(n, k)) time, O(1) space.
# <<< HIDE
