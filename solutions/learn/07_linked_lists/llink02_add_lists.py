"""llink02 · Add Two Lists, Node by Node  (easy · 15 min)

Lesson: Nodes and links: a list made of objects (learn/07_linked_lists)
Kind: write it yourself.

Problem
-------
`a` and `b` are the heads of two singly linked lists of numbers. Either may be None (an empty list), and the two
lists may have different lengths.

Return the head of a NEW linked list in which the node at position i holds the sum of the values at position i
of `a` and of `b`. Where one list has run out, the value of the other list is taken alone, so the result is as
long as the longer of the two. Return None if both lists are empty.

Leave `a` and `b` as they are, and do not use their nodes in the result: every node of the result is a new one.

Given helpers (not part of the exercise): `ListNode(val, next=None)`, `from_list([1, 2, 3])` builds a list and
returns its head, `to_list(head)` returns the values as a Python list.

Examples
--------
    to_list(add_lists(from_list([1, 2, 3]), from_list([10, 20, 30])))   ->  [11, 22, 33]
    to_list(add_lists(from_list([1, 2, 3, 4]), from_list([10])))        ->  [11, 2, 3, 4]
    to_list(add_lists(None, from_list([5, 6])))                         ->  [5, 6]
    add_lists(None, None)                                               ->  None

Constraints
-----------
0 <= length of each list <= 10^5. Values are integers and may be negative.

Aim for
-------
One walk over both lists at the same time: O(n + m) time. Build the result at the back and keep a name on its
last node, so that every new node costs O(1).
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Walk both lists with one loop. It must go on for as long as at least one of the two names is still on a "
    "node: `while cur_a or cur_b:`.",
    "Inside the loop either name can be None. Read `cur_a.val` and step `cur_a = cur_a.next` only under "
    "`if cur_a:`, and the same for `cur_b`.",
    "Build at the back, as in the lesson: keep `head` and `tail` of the result. The first new node is a special "
    "case (`head = node`); every later one is hung behind the tail (`tail.next = node`). Then `tail = node`.",
    "Do not walk to the end of the result for every new node, and do not put new nodes at the front: the "
    "first costs O(n) each time, the second gives the sums in the wrong order.",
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


def add_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    # >>> SOLUTION
    head: ListNode | None = None  # the result list
    tail: ListNode | None = None  # its last node, so that adding at the back needs no walk
    cur_a, cur_b = a, b
    while cur_a is not None or cur_b is not None:  # go on while either list still has a node
        value = 0
        if cur_a is not None:  # every dot needs a node on its left
            value += cur_a.val
            cur_a = cur_a.next
        if cur_b is not None:
            value += cur_b.val
            cur_b = cur_b.next
        node = ListNode(value)
        if head is None:
            head = node  # the first node of the result
        else:
            tail.next = node  # hang it behind the old tail
        tail = node
    return head
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + m) time; the result takes O(max(n, m)) nodes, and the walk itself O(1) extra space.
# The twist was walking two lists that end at different moments. The loop runs while EITHER name is on a node
#   (`or`), so inside it each name on its own may be None, and each dot needs its own `if`.
# With `and` in the test the loop stops when the shorter list ends, and the rest of the longer one is lost:
#   add_lists([1, 2, 3, 4], [10]) would give [11].
# Building at the back keeps the order. Putting each sum at the front is O(1) too, but gives the list reversed.
#   Walking to the end of the result for every new node gives the right list in O(n^2).
# The next lesson removes the `if head is None` special case with a dummy node in front of the result.
# Interviewers extend this to "add two numbers stored digit by digit": the same loop with a carry.
# <<< HIDE
