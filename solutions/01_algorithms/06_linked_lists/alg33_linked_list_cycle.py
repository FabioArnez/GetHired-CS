"""alg33 · Linked List Cycle  (easy · 15 min)

Pattern: fast/slow pointers (Floyd's tortoise and hare)              Similar: LeetCode 141
Why it matters: the O(1)-memory cycle detector. The same two-speed idea finds the middle of a list,
detects cycles in any iterated function x -> f(x) (Pollard's rho, "happy numbers", pseudo-random
generator periods) and finds a duplicate in an array without extra memory. The follow-up - where
does the cycle start? - is a favourite and needs a short proof.

Problem
-------
Return True if the linked list starting at `head` contains a cycle (following `next` pointers
eventually revisits a node), False if it reaches None. Use O(1) extra memory - no set of visited
nodes - and do not modify the list.

Given helpers: `ListNode(val, next=None)`; `from_list(values, pos=-1)` builds a list and, if
pos >= 0, links the tail back to the node at index pos (so pos = 0 makes the whole list a loop);
`to_list(head)` returns the values (it raises ValueError on a cyclic list).

Examples
--------
    has_cycle(from_list([3, 2, 0, -4], pos=1))  ->  True     the tail -4 links back to the 2
    has_cycle(from_list([1, 2], pos=0))         ->  True
    has_cycle(from_list([1], pos=0))            ->  True     a node pointing to itself
    has_cycle(from_list([1, 2, 3]))             ->  False
    has_cycle(None)                             ->  False

Constraints
-----------
0 <= number of nodes <= 10^5. Values may repeat (compare nodes, not values).

Aim for
-------
O(n) time, O(1) extra space.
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


def from_list(values: list[int], pos: int = -1) -> ListNode | None:
    """Build a linked list holding `values` and return its head (None for an empty list).
    If pos >= 0, the tail's next pointer is set to the node at index pos, creating a cycle."""
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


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
    "With O(n) memory you would store visited nodes in a set. Without memory: imagine two runners on the "
    "list, one twice as fast as the other.",
    "If there is no cycle, the fast runner reaches None. If there is one, both runners end up inside the "
    "loop, and the fast one gains one node per step on the slow one - so it must land exactly on it.",
    "slow = fast = head; while fast and fast.next: slow = slow.next; fast = fast.next.next; if slow "
    "is fast: return True. After the loop return False. "
    "{{Compare with `is` (same node), not values. :: Compare the pointers (same node), not the values. :: "
    "Compare with Rc::ptr_eq (same node), not the values.}}",
]
# <<< HIDE


def has_cycle(head: ListNode | None) -> bool:
    # >>> SOLUTION
    slow = fast = head
    while fast is not None and fast.next is not None:  # fast checks both steps before jumping
        slow = slow.next  # 1 step
        fast = fast.next.next  # 2 steps
        if slow is fast:  # identity, not equal values: values may repeat
            return True
    return False  # fast fell off the end: no cycle
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (once both pointers are in the cycle of length C, they meet within C steps),
#   O(1) space.
# Why they must meet: inside the cycle the gap between fast and slow shrinks by exactly 1 per step,
#   so it cannot jump over 0.
# Follow-up: where does the cycle start (LeetCode 142)?
#   Let mu = distance from head to the cycle start, C = cycle length. When they meet, slow has walked
#   s steps and fast 2s, and 2s - s = s is a multiple of C. So from the meeting point, walking mu more
#   steps lands on the start (s + mu is "mu steps into the list plus whole laps"). Hence: after the
#   meeting, put one pointer back at head and advance both ONE step at a time; they meet at the start.
#       p = head
#       while p is not slow: p, slow = p.next, slow.next
#       return p
#   Cycle length: keep one pointer fixed after the meeting and count steps until the other returns.
# Common bugs:
#   * Checking only `fast.next` (or only `fast`) before fast.next.next: AttributeError on None.
#   * Comparing values (slow.val == fast.val): wrong when values repeat.
#   * Starting fast = head.next with the loop condition from a different template: works if done
#     consistently, but the cycle-start proof above assumes both start at head.
#   * "Marking" visited nodes by changing their values or pointers: modifies the input.
# Other uses of fast/slow: middle of a list (when fast reaches the end, slow is at the middle),
#   Find the Duplicate Number (LeetCode 287: treat i -> nums[i] as a linked list), Happy Number (202).
# Related: alg34 (two pointers with a fixed gap instead of different speeds), alg85 (fast/slow to
# find the middle, then reverse and merge).
# <<< HIDE
