"""ltwo02 · Count the Pairs Within a Limit  (easy · 15 min)

Lesson: Two pointers: close in from both ends (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
`nums` is sorted from small to large and may hold equal values. Return how many pairs of positions `(i, j)`
with `i < j` have a sum of at most `limit`, that is `nums[i] + nums[j] <= limit`.

Pairs are counted by position, so equal values at different positions make different pairs.

Examples
--------
    count_pairs_within([1, 3, 4, 6, 9, 12], 10)   ->  7
    count_pairs_within([2, 2, 2], 4)              ->  3     (every two positions)
    count_pairs_within([5, 6, 7], 10)             ->  0
    count_pairs_within([-4, -1, 3], 0)            ->  2     (-4 with -1, and -4 with 3)
    count_pairs_within([8], 100)                  ->  0     (one value is not a pair)
    count_pairs_within([], 5)                     ->  0

Constraints
-----------
0 <= len(nums) <= 2 * 10^5. Values are integers and may be negative. `nums` is in non-decreasing order.

Aim for
-------
O(n) time and O(1) extra space. The answer itself can be about n^2 / 2, so there is no time to find the pairs
one at a time.
"""

from __future__ import annotations


def count_pairs_within(nums: list[int], limit: int) -> int:
    # TODO: your code here
    raise NotImplementedError
