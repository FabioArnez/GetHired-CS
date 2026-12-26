"""alg85 · Reorder a Linked List  (medium · 25 min)

Pattern: middle (fast/slow) + reverse the second half + merge alternately     Similar: LeetCode 143
Why it matters: a composition question. Each step is an easy exercise on its own (alg33, alg31,
alg32); the test is whether you can split the problem into those steps, say so before coding, and
get the hand-offs between them right - where exactly the middle is, and cutting the list there so
no cycle is left behind.

Problem
-------
`head` is the first node of a singly linked list L0 -> L1 -> ... -> Ln (or None). Rearrange it IN
PLACE into

    L0 -> Ln -> L1 -> Ln-1 -> L2 -> Ln-2 -> ...

i.e. alternately take one node from the front and one from the back until every node has been
used once. Relink the existing nodes: do not create new nodes and do not change any `.val`. The
function returns None; `head` stays the first node, and the last node of the result must have
next = None. Work iteratively with O(1) extra space: lists can have 10^5 nodes.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds
a list and returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    head = from_list([1, 2, 3, 4]);     reorder(head);  to_list(head)  ->  [1, 4, 2, 3]
    head = from_list([1, 2, 3, 4, 5]);  reorder(head);  to_list(head)  ->  [1, 5, 2, 4, 3]
    head = from_list([1, 2]);           reorder(head);  to_list(head)  ->  [1, 2]
    reorder(None)                                                       (nothing to do)

Constraints
-----------
0 <= number of nodes <= 10^5. Values may repeat (the tests check which NODE goes where).

Aim for
-------
O(n) time, O(1) extra space, no recursion. Name the three steps before you write any code.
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


def reorder(head: ListNode | None) -> None:
    # TODO: your code here
    raise NotImplementedError
