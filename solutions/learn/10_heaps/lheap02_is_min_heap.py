"""lheap02 · Is This List a Heap?  (easy · 12 min)

Lesson: Inside a heap: a tree kept in a list (learn/10_heaps)
Kind: write it yourself.

Problem
-------
Return `True` if the list `h` is a min-heap, and `False` otherwise.

Read the list as a tree, level by level: the children of index `i` are at `2 * i + 1` and `2 * i + 2`. The
list is a min-heap when the order rule holds everywhere: no item is smaller than its parent. Equal values are
allowed. The shape rule needs no check, because a list has no gaps.

A list with no items or with one item is a heap. Do not change `h`, and do not use `heapq`: the point is the
index arithmetic.

Examples
--------
    is_min_heap([2, 5, 3, 9, 6, 8, 4])   ->  True
    is_min_heap([1, 2, 3, 4])            ->  True    (a sorted list is always a heap)
    is_min_heap([3, 5, 4, 2])            ->  False   (index 3 holds 2, and its parent, index 1, holds 5)
    is_min_heap([7, 9, 6])               ->  False   (index 2 holds 6, and the root holds 7)
    is_min_heap([4, 4, 4])               ->  True    (equal is allowed)
    is_min_heap([])                      ->  True

Constraints
-----------
0 <= len(h) <= 10^6. Values are integers and may repeat.

Aim for
-------
O(n) time and O(1) extra space: one comparison per item.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The order rule is a statement about pairs: an item and its parent. How many such pairs does a list of "
    "n items have? Every item but the root has exactly one parent.",
    "Loop over the indices 1 to n - 1. The parent of index i is at `(i - 1) // 2`.",
    "The list is not a heap as soon as one item is smaller than its parent: `if h[i] < h[(i - 1) // 2]: "
    "return False`. If the loop finishes, return True.",
]
# <<< HIDE


def is_min_heap(h: list[int]) -> bool:
    # >>> SOLUTION
    for i in range(1, len(h)):  # every item but the root has exactly one parent
        if h[i] < h[(i - 1) // 2]:
            return False
    return True
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: one comparison for each item but the root: O(n) time, O(1) extra space. No check can do better
#   in the worst case, because every item can be the one that is out of place.
# Looking up from each child is the short way to write it: every index from 1 on has exactly one parent, so no
#   test for "does this child exist?" is needed. Looking down from each parent works as well, but then each of
#   `2 * i + 1` and `2 * i + 2` has to be tested against `len(h)` first, and the last parent may have only a
#   left child.
# Start the loop at 1, not at 0: for the root the formula gives (0 - 1) // 2 == -1, and `h[-1]` is the last
#   item of the list. The code would then compare the root with the last item and wrongly reject most heaps.
# `<` and not `<=`: a child that is equal to its parent obeys the rule.
# Common wrong ideas, each of which the tests catch: "the smallest item is in front" (necessary, not enough);
#   "the list is sorted" (enough, not necessary: [1, 9, 2] is a heap); "each level is larger than the level
#   above" (not necessary either: in [1, 9, 2, 10, 11, 3, 4] the 3 on the bottom level is smaller than the 9
#   above it, but 9 is not its parent).
# The twist compared with the lesson: the lesson applied the rule to one item at a time, by hand. Here you
#   decide which pairs to compare so that every parent and child is covered exactly once.
# Follow-up an interviewer may ask: "and a max-heap?" Turn the comparison round.
# <<< HIDE
