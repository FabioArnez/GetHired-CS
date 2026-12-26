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


# >>> HIDE
HINTS = [
    "To delete a node you must stand on the node BEFORE it. Deleting the head has no node before it - "
    "unless you add a dummy node in front of the head.",
    "Two pointers on the same list, `lead` n steps ahead of `trail`: when lead reaches the end, trail is n "
    "nodes from the end. Adjust by one so trail stops just before the target.",
    "{{dummy = ListNode(0, head); lead = trail = dummy; move lead n + 1 steps; then move both until "
    "lead is None; now trail.next is the node to delete: trail.next = trail.next.next. Return "
    "dummy.next. :: ListNode dummy(0, head); lead = trail = &dummy; move lead n + 1 steps; then move "
    "both until lead is null; now trail->next is the node to delete: trail->next = "
    "trail->next->next. Return dummy.next. :: Rust allows no second reference into the list while "
    "you change it, so take two passes: count the nodes, then walk a `&mut Option<Box<ListNode>>` "
    "len - n steps. It is the place that holds the node to delete: *place = "
    "place.take().unwrap().next.}}",
]
# <<< HIDE


def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    # >>> SOLUTION
    dummy = ListNode(0, head)  # a node before the head: deleting the head is no longer special
    lead = trail = dummy
    for _ in range(n + 1):  # gap of n + 1 nodes, so trail stops BEFORE the node to delete
        lead = lead.next
    while lead is not None:
        lead, trail = lead.next, trail.next
    # trail is now the (n + 1)-th node from the end (possibly the dummy).
    trail.next = trail.next.next
    return dummy.next
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(L) time with a single traversal, O(1) space.
# Checking the gap with a tiny case is the fastest way to get it right: [1, 2], n = 2 must delete the
#   head. lead moves 3 steps from dummy -> None immediately, so trail stays at dummy and we delete
#   dummy.next = the head. Always simulate the smallest cases out loud.
# Two-pass alternative: count the length L, then walk to node L - n (from the dummy) and unlink.
#   Same O(L); interviewers accept it and then ask for one pass.
# Common bugs:
#   * No dummy: returning `head` after deleting the head (the old head is returned).
#   * Gap of n instead of n + 1: trail stops ON the target, and you cannot unlink it from there.
#   * Returning `head` instead of `dummy.next`.
# Follow-ups interviewers ask:
#   * Middle node / split in halves?  Fast/slow pointers (alg33).
#   * Rotate the list right by k (LeetCode 61)?  Length + tail, k %= L, cut after node L - k - 1,
#     reconnect the tail to the old head.
#   * Delete a node given only a pointer to it (not the tail) (LeetCode 237)?  Copy the next node's
#     value into it and unlink the next node.
# Related: alg33 (fast/slow), alg32 (dummy head).
# <<< HIDE
