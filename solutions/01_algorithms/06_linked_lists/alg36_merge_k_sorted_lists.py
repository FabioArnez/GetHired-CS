"""alg36 · Merge k Sorted Lists  (hard · 30 min)

Pattern: k-way merge with a min-heap of (value, tie-breaker, node)    Similar: LeetCode 23
Why it matters: k-way merging is how external sort, LSM-tree compaction and sharded data pipelines
combine sorted runs, and a heap of "current heads" is the standard tool. {{In Python it also tests a
language detail: tuples compare element by element, and nodes cannot be compared, so equal values
need a tie-breaker. :: It also tests a
language detail: the heap of the library puts the largest first, and nodes have no useful order
of their own.}}

Problem
-------
`lists` is a list of k linked-list heads (any of them may be None), each list sorted in
non-decreasing order. Merge all of them into one sorted linked list by splicing the existing
nodes - do not create new value-carrying nodes (a temporary dummy node is fine) - and return
its head (None if every list is empty).

Given helpers: `ListNode(val, next=None)`, `from_list(values)`, `to_list(head)`. ListNode objects
do not support `<`, so they cannot be compared directly.

Examples
--------
    to_list(merge_k_lists([from_list([1, 4, 5]), from_list([1, 3, 4]), from_list([2, 6])]))
        ->  [1, 1, 2, 3, 4, 4, 5, 6]
    merge_k_lists([])                         ->  None
    merge_k_lists([None, None])               ->  None
    to_list(merge_k_lists([None, from_list([0])]))  ->  [0]

Constraints
-----------
0 <= k <= 10^4, total number of nodes N <= 10^5, values are arbitrary ints.

Aim for
-------
O(N log k) time, O(k) extra space. Merging the lists one after another is O(N k): say why.
"""

from __future__ import annotations

from dataclasses import dataclass

# >>> HIDE
import heapq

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


# >>> HIDE
HINTS = [
    "The next node of the answer is always one of the k current heads. How do you find the smallest of k "
    "candidates repeatedly, when one candidate changes each time?",
    "A min-heap of the current heads: pop the smallest, append it to the result (dummy head + tail), and "
    "push that node's successor. Each of the N nodes is pushed and popped once: O(N log k).",
    "{{Push tuples (node.val, i, node) where i is the index of the list. When two values are equal, "
    "Python compares the next tuple element; without the unique i it would compare two ListNodes and "
    "raise TypeError. :: priority_queue is a MAX-heap: use greater<> to turn it round. Push "
    "pair{node->val, i} where i is the index of the list, or give the queue a comparison of your own "
    "that looks at node->val. :: BinaryHeap is a MAX-heap: wrap the entries in Reverse. Push "
    "Reverse((node.val, i)) where i is the index of the list, and leave the nodes in the vector of "
    "lists: a ListNode has no order of its own.}}",
]
# <<< HIDE


def merge_k_lists(lists: list[ListNode | None]) -> ListNode | None:
    # >>> SOLUTION
    # Heap entries are (value, list index, node). The index is unique among entries in the heap, so a
    # tie on value is broken by it and Python never has to compare two ListNode objects.
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node is not None]
    heapq.heapify(heap)  # O(k)
    dummy = ListNode(0)
    tail = dummy
    while heap:
        _, i, node = heapq.heappop(heap)  # smallest current head
        tail.next = node
        tail = node
        if node.next is not None:
            heapq.heappush(heap, (node.next.val, i, node.next))  # its successor takes its place
    return dummy.next  # the last node popped is the overall maximum, whose next is already None
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(N log k) time (N pushes/pops on a heap of size <= k), O(k) extra space.
# Why the tie-breaker: heapq compares tuples lexicographically. (1, node_a) vs (1, node_b) falls through
#   to node_a < node_b, and ListNode defines no ordering -> TypeError: '<' not supported. The list index
#   i is unique among heap entries (each list has at most one node in the heap at a time), so the
#   comparison always stops at i. A global counter (itertools.count()) works too and also makes the
#   merge stable. Defining ListNode.__lt__ is a third option, but changes the given class.
# Alternative with the same complexity: divide and conquer - merge lists pairwise (alg32) in rounds:
#   k -> k/2 -> ... -> 1 lists, log k rounds of O(N) work each. No heap, no tie issue.
# Why one-by-one merging is O(N k): the growing result is re-walked at every merge; with k lists of
#   N/k nodes, the i-th merge costs ~ i N / k, and the sum over i is ~ N k / 2.
# Common bugs:
#   * Pushing (val, node) only: works until two values are equal, then TypeError.
#   * Pushing None heads (empty lists) into the heap.
#   * Collecting all values, sorting and building NEW nodes: O(N log N), correct values, but not what
#     was asked (splicing), and it allocates N nodes.
# Follow-ups interviewers ask:
#   * The lists are huge files on disk?  Exactly this, with a buffered reader per file (external sort).
#   * k-th smallest element across k sorted arrays / in a sorted matrix (LeetCode 378)?  Same heap,
#     stop after k pops (or binary search on the value).
#   * Smallest range covering an element from each list (LeetCode 632)?  Heap of heads + track the max.
# Related: alg32 (merge two sorted lists: the building block of the divide-and-conquer version).
# <<< HIDE
