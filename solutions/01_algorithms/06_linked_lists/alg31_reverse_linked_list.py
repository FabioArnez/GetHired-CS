"""alg31 · Reverse a Linked List  (easy · 15 min)

Pattern: three pointers (prev, cur, nxt), rewire one link per step     Similar: LeetCode 206
Why it matters: the pointer-manipulation warm-up. It shows whether you can keep an invariant over
mutable references without losing the rest of the list - the same care you need in any in-place
algorithm. Interviewers often ask for the recursive version next.

Problem
-------
`head` is the first node of a singly linked list (or None for an empty list). Reverse the list IN
PLACE - rewire the existing nodes' `next` pointers, do not create new nodes - and return the new
head (the old tail). Write it iteratively: lists can have 10^5 nodes, far deeper than {{Python's
default recursion limit (1000) :: the call
stack allows}}.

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


# >>> HIDE
HINTS = [
    "Walk the list once. At each node you want to point node.next backwards - but then you lose the way "
    "forwards. What must you save first?",
    "Keep prev (the already-reversed part, initially None) and cur (the rest). Save nxt = cur.next, then "
    "set cur.next = prev, then advance: prev = cur, cur = nxt.",
    "When cur becomes None, prev is the old tail, i.e. the new head. Return prev. Empty and one-node lists "
    "need no special case.",
]
# <<< HIDE


def reverse_list(head: ListNode | None) -> ListNode | None:
    # >>> SOLUTION
    prev: ListNode | None = None  # head of the part already reversed
    cur = head  # head of the part still to reverse
    while cur is not None:
        nxt = cur.next  # save the way forward before overwriting it
        cur.next = prev  # flip one link
        prev, cur = cur, nxt  # advance both pointers
    return prev  # the old tail
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space.
# Invariant (say it out loud): `prev` is the reversed version of the nodes already visited, `cur` is
#   the untouched remainder, and no node is reachable from both.
# Recursive version (O(n) stack; RecursionError in Python beyond ~1000 nodes):
#     def reverse_rec(head):
#         if head is None or head.next is None:
#             return head
#         new_head = reverse_rec(head.next)
#         head.next.next = head   # the node after head now points back to head
#         head.next = None        # head becomes the tail - forgetting this creates a 2-cycle
#         return new_head
# Common bugs:
#   * Overwriting cur.next before saving it (the rest of the list is lost).
#   * Returning `head` (now the tail) or `cur` (None) instead of `prev`.
#   * In the recursive version, forgetting head.next = None (a cycle between the first two nodes).
# Follow-ups interviewers ask:
#   * Reverse only positions left..right (LeetCode 92)?  Walk to the node before `left` (dummy head
#     helps when left = 1), reverse right-left+1 nodes with the same loop, reconnect both ends.
#   * Reverse in groups of k (LeetCode 25)?  The same sub-routine applied block by block.
#   * Palindrome check in O(1) space (LeetCode 234)?  Find the middle with fast/slow pointers
#     (alg33), reverse the second half, compare, (optionally) reverse it back.
# Next: alg32 (merge with a dummy head), alg33 (fast/slow pointers).
# <<< HIDE
