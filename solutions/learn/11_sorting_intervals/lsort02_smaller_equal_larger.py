"""lsort02 · Smaller, Equal, Larger  (medium · 15 min)

Lesson: How sorting works: merge sort and quicksort (learn/11_sorting_intervals)
Kind: write it yourself.

Problem
-------
Rearrange `nums` in place into three groups: first every value smaller than `pivot`, then every value equal
to `pivot`, then every value larger than `pivot`. Return the two boundaries as a tuple `(a, b)`:

    nums[:a]    holds the values smaller than pivot,
    nums[a:b]   holds the values equal to pivot,
    nums[b:]    holds the values larger than pivot.

The order inside a group does not matter. `pivot` need not occur in the list; then a == b. Change the list
only by swapping two of its positions: no second list, no sorting.

Examples
--------
    nums = [5, 2, 8, 5, 1, 9, 5]
    three_way(nums, 5)     ->  (2, 5)     nums is now, for example, [2, 1, 5, 5, 5, 9, 8]

    nums = [4, 7, 1]
    three_way(nums, 5)     ->  (2, 2)     nums is now, for example, [4, 1, 7]: no value equals 5

    three_way([], 3)       ->  (0, 0)
    three_way([6, 6], 6)   ->  (0, 2)

Constraints
-----------
0 <= len(nums) <= 10^5. Values are integers and may repeat.

Aim for
-------
One pass: O(n) time and O(1) extra space.

Similar: LeetCode 75
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The partition of the lesson keeps one boundary. Keep two, and a third position for the walk: everything "
    "before `lo` is smaller, everything from `lo` up to `mid` is equal, everything from `hi` on is larger, and "
    "the cells from `mid` up to `hi` have not been looked at yet.",
    "Look at nums[mid]. If it equals the pivot it is in the right stretch already: move `mid` on. If it is "
    "smaller, swap it with nums[lo] and move both `lo` and `mid` on.",
    "If it is larger, move `hi` one cell to the left and swap nums[mid] with nums[hi]. Do not move `mid`: the "
    "value that came from the right end has not been looked at yet.",
    "Start with lo = mid = 0 and hi = len(nums), loop while mid < hi, and return (lo, mid).",
]
# <<< HIDE


def three_way(nums: list[int], pivot: int) -> tuple[int, int]:
    # >>> SOLUTION
    lo, mid, hi = 0, 0, len(nums)
    # nums[:lo] is smaller, nums[lo:mid] is equal, nums[mid:hi] is not looked at yet, nums[hi:] is larger
    while mid < hi:
        if nums[mid] < pivot:
            nums[lo], nums[mid] = nums[mid], nums[lo]  # the value that comes back is equal to the pivot,
            lo += 1  # or it is nums[mid] itself: either way it has been looked at
            mid += 1
        elif nums[mid] > pivot:
            hi -= 1
            nums[mid], nums[hi] = nums[hi], nums[mid]  # the value that comes back is unknown: mid stays
        else:
            mid += 1
    return lo, mid
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, because every round either moves `mid` to the right or `hi` to the left, and O(1)
#   extra space.
# The twist was the third group, and with it the asymmetry of the two swaps. After a swap with nums[lo], the
#   value that arrives at `mid` has been looked at before (it is equal to the pivot, or lo == mid and nothing
#   moved), so `mid` goes on. After a swap with nums[hi], the value that arrives is new, so `mid` stays.
#   Moving `mid` on in that case is the classic bug: try [9, 5, 1] with the pivot 5.
# What holds before and after every round (say it aloud in an interview): nums[:lo] < pivot,
#   nums[lo:mid] == pivot, nums[hi:] > pivot. When mid meets hi, nothing is left that has not been looked at.
# Why quicksort wants this: with the two groups of the lesson, a list of n equal values is the worst case,
#   because every partition leaves one side empty. With three groups the equal values are finished after one
#   partition, and only the two outer groups are sorted further.
# Follow-up: can it be done so that every group keeps its original order? Not with O(1) extra space in one
#   pass of swaps. Building three lists and joining them keeps the order and costs O(n) extra space.
# The problem is known as the Dutch national flag problem (three colours in the order of the flag).
# <<< HIDE
