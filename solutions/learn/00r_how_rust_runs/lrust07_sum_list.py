"""lrust07 · Sum of a Linked List  (easy · 8 min)

Lesson: Nodes: Box, Rc and RefCell (learn/00r_how_rust_runs)
Kind: complete the missing lines.

Problem
-------
Return the sum of the values of a linked list. An empty list has the sum 0.

Given helpers: `ListNode(val, next=None)`; `from_list(values)` builds a list and returns its first node.

Examples
--------
    list_total(from_list([4, 7, 1]))  ->  12
    list_total(None)                  ->  0

Constraints
-----------
0 <= number of nodes <= 10^5. The values are 32-bit integers, up to about 2.1 * 10^9. Their sum can be much larger.

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "`cur` is a reference to an `Option<Box<ListNode>>`. `while let Some(node) = cur` runs as long as there is a node.",
    "In the loop: add `i64::from(node.val)`, then go on with `cur = &node.next;`.",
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


def list_total(head: ListNode | None) -> int:
    total = 0
    # >>> SOLUTION
    while head is not None:
        total += head.val
        head = head.next
    # <<< SOLUTION
    return total


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space. Python's integers grow as needed, so the size of the sum is no topic here.
# <<< HIDE
