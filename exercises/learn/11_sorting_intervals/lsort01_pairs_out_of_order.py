"""lsort01 · Pairs Out of Order  (easy · 10 min)

Lesson: How sorting works: merge sort and quicksort (learn/11_sorting_intervals)
Kind: complete the missing lines. The merge sort is given.

Problem
-------
Two positions i < j of a list are out of order when the value at i is larger than the value at j. Equal
values are not out of order. `out_of_order(nums)` returns how many such pairs of positions `nums` has: 0 for
a sorted list, and n * (n - 1) / 2 for n different values in descending order.

Checking every pair costs O(n^2). A merge sort can count the pairs while it sorts. A pair lies inside the
left half, or inside the right half, or it has one value in each half. The two recursive calls count the
first two kinds. The merge counts the third kind: when the front of `right` is moved to the output while
values of `left` are still waiting, it jumps ahead of every one of them.

`merge_and_count(left, right)` takes two sorted lists and returns a tuple: the merged list, and the number of
pairs (x from `left`, y from `right`) with x > y.

Examples
--------
    out_of_order([1, 2, 3])               ->  0
    out_of_order([3, 1, 2])               ->  2     (3 before 1, and 3 before 2)
    out_of_order([2, 2, 1])               ->  2     (each 2 before the 1; the two 2s are not out of order)
    out_of_order([4, 3, 2, 1])            ->  6
    merge_and_count([2, 5], [1, 5, 7])    ->  ([1, 2, 5, 5, 7], 2)     (2 before 1, and 5 before 1)

Aim for
-------
O(n log n) time: the merge still does one step per value. `nums` is not changed.
"""

from __future__ import annotations


def out_of_order(nums: list[int]) -> int:
    return sort_and_count(nums)[1]


def sort_and_count(nums: list[int]) -> tuple[list[int], int]:
    """The sorted values of `nums`, and its number of pairs that are out of order."""
    if len(nums) <= 1:  # base case: nothing to sort, no pair
        return list(nums), 0
    mid = len(nums) // 2  # 1. split
    left, inside_left = sort_and_count(nums[:mid])  # 2. sort the halves, and count the pairs inside each
    right, inside_right = sort_and_count(nums[mid:])
    merged, across = merge_and_count(left, right)  # 3. merge, and count the pairs across the cut
    return merged, inside_left + inside_right + across


def merge_and_count(left: list[int], right: list[int]) -> tuple[list[int], int]:
    out: list[int] = []
    count = 0
    i, j = 0, 0
    while i < len(left) and j < len(right):
        # Compare the two fronts: `take_left` must be True when the front of `left` is the one to move.
        # Mind the tie.
        # TODO: your code here
        raise NotImplementedError
        if take_left:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
            # The value that was moved stood behind all of `left` in the input. With how many values of
            # `left` did it form a pair that is out of order? Add that number to `count`.
            # TODO: your code here
            raise NotImplementedError
    out.extend(left[i:])  # one list has run out: copy the rest of the other
    out.extend(right[j:])
    return out, count
