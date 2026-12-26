"""llink06 · Split a List Into Two Halves  (easy · 15 min)

Lesson: Two pointers on a list: fast and slow, and a fixed gap (learn/07_linked_lists)
Kind: write it yourself.

Problem
-------
`head` is the first node of a singly linked list (or None for an empty list). Cut the list into two halves, in
place, and return the first node of the second half.

  * With an even number of nodes, both halves have the same length.
  * With an odd number, the first half gets the extra node.
  * After the call, `head` is still the first node of the first half, and the last node of the first half has
    `next` set to None. The second half ends where the list ended.
  * A list with fewer than two nodes has no second half: return None and leave the list as it is.

Cut by changing one link: no new nodes, and no `val` changes.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    head = from_list([1, 2, 3, 4]);     second = split_in_half(head)
    to_list(head), to_list(second)      ->  [1, 2], [3, 4]

    head = from_list([1, 2, 3, 4, 5]);  second = split_in_half(head)
    to_list(head), to_list(second)      ->  [1, 2, 3], [4, 5]

    head = from_list([7]);              split_in_half(head)  ->  None      (to_list(head) is still [7])
    split_in_half(None)                 ->  None

Constraints
-----------
0 <= number of nodes <= 10^5.

Aim for
-------
One pass with a slow and a fast pointer, without counting the nodes: O(n) time, O(1) extra space.

Similar: the first step of merge sort on a linked list (LeetCode 148)
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "To cut, you must stand on the LAST node of the first half and set its `next` to None. Which position is "
    "that for 4 nodes, and for 5?",
    "It is the first of the two middle nodes when the length is even (position (n - 1) // 2). The lesson's "
    "table says which test of the loop makes `slow` end there: `while fast.next and fast.next.next:`.",
    "That test reads `fast.next` straight away, so deal with the empty list first: `if head is None: return None`.",
    "After the loop: `second = slow.next`, then `slow.next = None`, then `return second`. Save before you cut.",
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


def split_in_half(head: ListNode | None) -> ListNode | None:
    # >>> SOLUTION
    if head is None:
        return None
    slow = head
    fast = head
    # fast jumps only if it lands on a node, so slow ends on the FIRST middle: the last node of the first half
    while fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next
    second = slow.next  # save what the next line cuts off
    slow.next = None  # cut: the first half ends here
    return second
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, one pass; O(1) extra space.
# The twist is the choice of middle. The cut is made BEHIND the node on which `slow` ends, so `slow` must end on
#   the last node of the first half: position (n - 1) // 2, the first middle when n is even. The usual test,
#   `while fast and fast.next:`, ends one node later for even n, and [1, 2, 3, 4] would split into [1, 2, 3], [4].
# Another way to end on the same node: keep the usual test, `while fast and fast.next:`, and start `fast` one
#   node ahead, on `head.next`.
# One node: the loop does not run, `second` is None, and `slow.next = None` changes nothing. So the "fewer than
#   two nodes" rule needs no code of its own, apart from the empty list.
# The order of the last lines: `slow.next` is the only way to the second half, so it gets a name before it is
#   set to None.
# Forgetting the cut is the classic slip: both "halves" then share the tail, and whatever is done to the second
#   half later also happens to the end of the first.
# Follow-up: merge sort on a linked list is "split in half, sort each half, merge the two", O(n log n).
# <<< HIDE
