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


def is_min_heap(h: list[int]) -> bool:
    # TODO: your code here
    raise NotImplementedError
