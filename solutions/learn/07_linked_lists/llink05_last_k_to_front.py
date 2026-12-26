"""llink05 · Move the Last k Nodes to the Front  (easy · 10 min)

Lesson: Two pointers on a list: fast and slow, and a fixed gap (learn/07_linked_lists)
Kind: complete the missing lines. The gap is opened for you, and the test of the loop is given.

Problem
-------
`head` is the first node of a singly linked list with n nodes, and 1 <= k < n. Cut off the last k nodes and
put them, in their order, in front of the rest. Return the first node of the result.

Move the nodes by changing links: no new nodes, and no `val` changes.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    to_list(last_k_to_front(from_list([1, 2, 3, 4, 5]), 2))   ->  [4, 5, 1, 2, 3]
    to_list(last_k_to_front(from_list([1, 2, 3, 4, 5]), 4))   ->  [2, 3, 4, 5, 1]
    to_list(last_k_to_front(from_list([7, 8]), 1))            ->  [8, 7]

Aim for
-------
One walk, without counting the nodes first: O(n) time, O(1) extra space.

Similar: LeetCode 61 (with k smaller than the length)
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Part 2 is the fixed gap of the lesson: each round moves `front` one link and `back` one link.",
    "The loop stops when `front` is ON the last node. `back` is k links behind it, so `back` is the last node "
    "that stays at the back, and `back.next` is the first of the k nodes that move.",
    "Three links: remember `back.next` under a name (it is the new first node), cut with `back.next = None`, "
    "and join with `front.next = head`.",
    "Save before you cut: `new_head = back.next` must come before `back.next = None`.",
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


def last_k_to_front(head: ListNode, k: int) -> ListNode:
    front = head
    for _ in range(k):  # 1. open the gap: front is k nodes ahead of the head
        front = front.next
    back = head
    while front.next is not None:  # 2. move both together until front is ON the last node
        # >>> SOLUTION
        front = front.next
        back = back.next
        # <<< SOLUTION
    # 3. back is now the node before the last k nodes, and front is the last node.
    #    Remember the first of the last k nodes, cut the list behind back, and tie the last node to the old head.
    # >>> SOLUTION
    new_head = back.next  # save what the next line cuts off
    back.next = None  # back becomes the last node
    front.next = head  # the old last node now leads to the old first node
    # <<< SOLUTION
    return new_head


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, one walk; O(1) extra space.
# The twist: the loop stops with `front` ON the last node (`while front.next`), not past it (`while front`).
#   Two things follow. `front` is a node, so the old tail can be tied to the old head. And `back` is one node
#   further from the end than in the lesson's kth_from_end: it is the node BEFORE the last k, which is the node
#   whose link has to be cut.
# Check the gap on [1, 2, 3, 4, 5] with k = 2: front starts on 3, the loop moves both twice, front is on 5 and
#   back on 3. The last two nodes, 4 and 5, are behind back.
# The order of the three links: `back.next` is the only way to the node 4, so it gets a name before it is set
#   to None. The other two lines can swap places.
# No dummy is needed: k < n means that the first node of the result is never the old head, and the node before
#   the cut always exists.
# The full "rotate right by k" allows any k >= 0. Then k must be reduced to k % n, and that needs the length:
#   count the nodes in a first walk (which also finds the tail), then walk n - k - 1 links to the cut.
# <<< HIDE
