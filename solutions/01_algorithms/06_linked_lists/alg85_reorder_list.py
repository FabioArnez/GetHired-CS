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


# >>> HIDE
HINTS = [
    "With O(n) memory this is easy: put the nodes in {{a Python list :: a vector :: a Vec}} and "
    "relink them with two indices, one from each end. Without it, the trouble is that you cannot "
    "walk backwards from the tail. Which part of the list do you need to visit backwards?",
    "Only the second half is visited back to front. So: (1) find the middle with slow/fast pointers, "
    "(2) cut the list there and reverse the second half, (3) merge the two halves by alternating nodes.",
    "slow = fast = head; while fast.next and fast.next.next: slow, fast = slow.next, fast.next.next. "
    "second = slow.next; slow.next = None (the cut). Reverse `second` with the prev/cur loop. Then while "
    "second: save first.next and second.next, set first.next = second and second.next = saved first.next, "
    "advance both.",
]
# <<< HIDE


def reorder(head: ListNode | None) -> None:
    # >>> SOLUTION
    if head is None or head.next is None:
        return  # 0 or 1 node: already in the required order

    # 1. Find the end of the first half. With this loop condition `slow` stops on the middle node
    #    (odd n) or on the left of the two middle nodes (even n), so the first half is never
    #    shorter than the second: 1 2 3 | 4 5 and 1 2 | 3 4.
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next

    # 2. Cut after `slow` (otherwise the old middle still points into the second half and the
    #    merged list ends in a cycle), then reverse the second half (alg31).
    second = slow.next
    slow.next = None
    prev: ListNode | None = None
    while second is not None:
        nxt = second.next
        second.next = prev
        prev, second = second, nxt
    second = prev  # head of the reversed second half: Ln, Ln-1, ...

    # 3. Merge alternately: first0, second0, first1, second1, ... (alg32 without comparisons).
    #    The second half is never longer, so it runs out first; the first half's remaining node
    #    (if any) already ends with next = None thanks to the cut.
    first = head
    while second is not None:
        first_next, second_next = first.next, second.next  # save both ways forward
        first.next = second
        second.next = first_next
        first, second = first_next, second_next
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (fast walks the list once to find the middle, the reversal touches n/2
#   nodes, the merge all n), O(1) extra space: a handful of pointers.
# It is three earlier exercises glued together - say so up front, it structures the interview:
#   alg33 (fast/slow pointers find the middle), alg31 (reverse a list), alg32 (merge two lists;
#   here the merge alternates instead of comparing values).
#
# The middle, for even and odd lengths (simulate both out loud):
#   n = 5: 1 2 3 4 5 -> slow stops at 3 -> halves 1 2 3 | 4 5 -> 1 2 3 + 5 4 -> 1 5 2 4 3.
#   n = 4: 1 2 3 4   -> slow stops at 2 -> halves 1 2 | 3 4   -> 1 2 + 4 3   -> 1 4 2 3.
#   What the merge needs: the FIRST half must be at least as long as the second (the merge starts
#   and ends with a first-half node, and leftover first-half nodes stay attached in order). The
#   condition `fast.next and fast.next.next` gives halves that differ by at most one. The other
#   common template, `while fast and fast.next`, stops one node later for even n (1 2 3 | 4); that
#   still produces the right order, but you should be able to say WHY, not discover it by luck.
#   Splitting BEFORE the middle is the bug: with 1 2 | 3 4 5 the merge loop runs out of first-half
#   nodes while the reversed half still holds node 3, and first.next fails on None.
#
# The cut: forgetting slow.next = None leaves the last node of the first half pointing at the old
#   L(mid+1), which after the reversal is the TAIL of the reversed half - the result loops forever.
#   The tests check that the last node's next is None.
#
# O(n)-space alternative (a fine first answer, then optimise):
#     nodes = []
#     while head: nodes.append(head); head = head.next
#     i, j = 0, len(nodes) - 1
#     while i < j:
#         nodes[i].next = nodes[j]; i += 1
#         if i == j: break
#         nodes[j].next = nodes[i]; j -= 1
#     nodes[i].next = None          # the last node placed - the same cycle bug if you forget it
#   A deque works too: popleft / pop alternately. Both are O(n) time and O(n) extra space.
#
# Common bugs:
#   * Reassigning the parameter `head` and expecting the caller to see it: the caller keeps its own
#     reference to L0, which is why L0 must stay first (it does: the order starts with L0).
#   * Changing .val instead of relinking (fails the "nodes, not values" requirement).
#   * Recursion (e.g. a recursive reverse): RecursionError at 10^5 nodes.
# Follow-ups interviewers ask:
#   * Palindrome linked list in O(1) space (LeetCode 234)?  Same steps 1 and 2, then compare the
#     halves instead of merging (and reverse back to restore the input).
#   * Maximum twin sum (LeetCode 2130)?  Same split + reverse, then sum pairs while walking both halves.
#   * Odd-even list (LeetCode 328)?  Different reordering, same "two tails, splice, cut" care.
# Related: alg31, alg32, alg33, alg34.
# <<< HIDE
