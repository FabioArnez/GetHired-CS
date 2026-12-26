"""lcpp03 · Sum of a Linked List  (easy · 8 min)

Lesson: Pointers, numbers and undefined behaviour (learn/00c_how_cpp_runs)
Kind: complete the missing lines.

Problem
-------
Return the sum of the values of a linked list. An empty list has the sum 0.

Given helpers: `ListNode(val, next=None)`; `from_list(values)` builds a list and returns its first node.

Examples
--------
    sum_list(from_list([4, 7, 1]))  ->  12
    sum_list(None)                  ->  0

Constraints
-----------
0 <= number of nodes <= 10^5. The values are 32-bit integers, up to about 2.1 * 10^9. Their sum can be much larger.

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations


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


def sum_list(head: ListNode | None) -> int:
    total = 0
    # TODO: your code here
    raise NotImplementedError
    return total
