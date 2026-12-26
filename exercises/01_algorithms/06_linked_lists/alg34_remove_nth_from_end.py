"""alg34 · Remove the N-th Node From the End  (medium · 20 min)

Pattern: two pointers with a fixed gap + dummy head                  Similar: LeetCode 19
Why it matters: combines the two linked-list tools you need most - a dummy node so that deleting
the head is not a special case, and a leader/follower pair of pointers so that "n from the end" is
found in one pass without knowing the length. Off-by-one reasoning is what is being tested.

Problem
-------
Remove the n-th node counting from the END of the list (n = 1 is the last node) and return the
head of the resulting list (None if the list becomes empty). Unlink the node in place - the other
nodes must be the original objects, in their original order. n is always valid:
1 <= n <= length of the list.

Given helpers: `ListNode(val, next=None)`, `from_list(values)`, `to_list(head)`.

Examples
--------
    to_list(remove_nth_from_end(from_list([1, 2, 3, 4, 5]), 2))  ->  [1, 2, 3, 5]
    to_list(remove_nth_from_end(from_list([1, 2]), 1))           ->  [1]
    to_list(remove_nth_from_end(from_list([1, 2]), 2))           ->  [2]      the head is removed
    remove_nth_from_end(from_list([1]), 1)                       ->  None

Constraints
-----------
1 <= length <= 10^5, 1 <= n <= length.

Aim for
-------
O(length) time, O(1) extra space. Two passes (count, then walk) is fine to state; one pass is the goal.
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


def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    # TODO: your code here
    raise NotImplementedError
