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


# >>> HIDE
HINTS = [
    "Repeatedly take the smaller of the two current heads and append it to the result. The awkward part is "
    "the very first append (the result has no tail yet).",
    "Create a throwaway node `dummy = ListNode(0)` and a pointer `tail = dummy`. Appending is always "
    "tail.next = node; tail = node. At the end return dummy.next.",
    "while a and b: move the smaller head (a.val <= b.val takes a) to tail.next and advance that "
    "list. After the loop at most one list is non-empty: attach it whole with "
    "{{tail.next = a or b :: tail->next = a ? a : b :: tail.next = a.or(b)}}.",
]
# <<< HIDE


def merge_two_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    # >>> SOLUTION
    dummy = ListNode(0)  # placeholder before the real head: no special case for the first node
    tail = dummy  # last node of the merged list so far
    while a is not None and b is not None:
        if a.val <= b.val:  # <= keeps equal values from `a` first (a stable merge)
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a if a is not None else b  # the leftover part is already sorted: splice it whole
    return dummy.next
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + m) time, O(1) extra space (only pointers move; no node is copied).
# Why the dummy head: without it you must pick the first node before the loop (and handle one or both
#   lists being empty) - three extra branches, each a chance for a bug.
# Recursive version (elegant, O(n + m) stack - RecursionError for long lists in Python):
#     def merge(a, b):
#         if a is None or b is None:
#             return a or b
#         if a.val <= b.val:
#             a.next = merge(a.next, b); return a
#         b.next = merge(a, b.next); return b
# Common bugs:
#   * Forgetting to attach the leftover list (the result stops at the shorter list's end).
#   * Advancing `tail` before setting tail.next, or forgetting to advance it (you keep overwriting).
#   * Using `while a or b` and then comparing a.val with b.val when one is None.
# Follow-ups interviewers ask:
#   * Merge k lists?  alg36 (heap, or pairwise merging in log k rounds).
#   * Sort a linked list in O(n log n) (LeetCode 148)?  Split at the middle with fast/slow pointers,
#     sort both halves, merge with this function.
#   * Remove duplicates while merging?  Skip a node when node.val == tail.val (with care at the start).
# Related: alg31 (pointer rewiring), alg36 (k-way merge).
# <<< HIDE
