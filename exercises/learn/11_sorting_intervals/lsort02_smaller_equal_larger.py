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


def three_way(nums: list[int], pivot: int) -> tuple[int, int]:
    # TODO: your code here
    raise NotImplementedError
