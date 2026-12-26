"""lbs04 · The k-th Missing Number  (medium · 20 min)

Lesson: Not plainly sorted: which half can go? (learn/06_binary_search)
Kind: write it yourself.

Problem
-------
`nums` is a list of different positive integers, sorted from small to large. Count upwards from 1: some positive
integers are not in the list. Return the `k`-th of them, where k >= 1.

The number you are looking for is not in the list, so there is no value to search for. Find a question about
one position of the list whose answers switch once, and work out the answer from the place where they switch.

Examples
--------
    kth_missing([2, 3, 4, 7, 11], 1)   ->  1      (missing: 1, 5, 6, 8, 9, 10, 12, ...)
    kth_missing([2, 3, 4, 7, 11], 5)   ->  9
    kth_missing([2, 3, 4, 7, 11], 7)   ->  12     (beyond the last value of the list)
    kth_missing([1, 2, 3, 4], 2)       ->  6      (missing: 5, 6, 7, ...)
    kth_missing([], 3)                 ->  3

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= nums[i] <= 10^9, 1 <= k <= 10^9.

Aim for
-------
O(log n) time, O(1) extra space. Counting upwards from 1 can take a billion steps, and walking along the list
is O(n): do neither.

Similar: LeetCode 1539
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Stand at position i. How many positive integers smaller than nums[i] are missing from the list? You can "
    "work it out from nums[i] and i alone, without looking at any other value.",
    "If nothing were missing, nums[i] would be i + 1. So exactly nums[i] - (i + 1) numbers are missing in front "
    "of nums[i]. Along the list that count never gets smaller: 'is the count at least k?' runs no, ..., no, "
    "yes, ..., yes.",
    "Find the first position where the count is at least k with the boundary loop: `lo, hi = 0, len(nums)` and "
    "the test `nums[mid] - (mid + 1) >= k`. The result lo may be len(nums): then every value of the list is "
    "smaller than the answer.",
    "The boundary lo is the number of list values that are smaller than the answer. In front of the answer "
    "stand those lo values and k - 1 missing numbers, so the answer is `k + lo`.",
]
# <<< HIDE


def kth_missing(nums: list[int], k: int) -> int:
    # >>> SOLUTION
    # missing(i) = nums[i] - (i + 1): how many positive integers smaller than nums[i] are not in the list.
    # It never gets smaller as i grows, so "missing(i) >= k" runs no, ..., no, yes, ..., yes.
    lo, hi = 0, len(nums)  # len(nums) means "no position passes": the answer lies beyond the last value
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] - (mid + 1) >= k:
            hi = mid  # at least k numbers are missing in front of nums[mid]: the answer is smaller than it
        else:
            lo = mid + 1  # fewer than k are missing in front of nums[mid]: the answer is larger than it
    # Exactly lo values of the list are smaller than the answer. Counting from 1 up to the answer you pass
    # those lo values and k missing numbers, the answer being the k-th.
    return k + lo
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time, O(1) space. The size of k and of the values does not matter.
# The recipe on this problem:
#   1. What am I looking for? Not a position of the answer (it is not in the list), but the number of list
#      values that are smaller than the answer.
#   2. The question at mid: "are at least k numbers missing in front of nums[mid]?", computed as
#      nums[mid] - (mid + 1) >= k. The property that makes it work: the values are different and sorted, so
#      from one position to the next the value grows by at least 1 and the count of missing numbers never falls.
#   3. Yes: the answer is smaller than nums[mid], keep the left part with `hi = mid`. No: `lo = mid + 1`.
#   4. Both moves shrink the range, and mid < hi <= len(nums) is a valid index.
# Why `k + lo`: on [2, 3, 4, 7, 11] with k = 5 the counts are 1, 1, 1, 3, 6. The first count of at least 5
#   is at position 4, so four values (2, 3, 4, 7) are smaller than the answer, and the answer is 5 + 4 = 9.
# Classic bugs:
#   * `> k` in place of `>= k`: when exactly k numbers are missing in front of nums[mid], the k-th of them is
#     smaller than nums[mid], so that position must pass.
#   * Returning nums[lo - 1] + something: needs a special case for lo == 0. `k + lo` needs none.
# The slow ways: counting upwards with a set of the values is O(k + n), and one pass along the list is O(n).
# <<< HIDE
