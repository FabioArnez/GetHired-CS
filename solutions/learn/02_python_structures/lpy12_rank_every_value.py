"""lpy12 · Rank Every Value  (easy · 15 min)

Lesson: Sorting and binary search (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
Give every value in `nums` its rank. The smallest value has rank 1, the next larger value has rank 2, and so
on. Equal values share a rank, and no rank is left out. Return the ranks as a new list, in the order of the
original values. Do not change `nums`.

Examples
--------
    ranks([40, 10, 20, 30])   ->  [4, 1, 2, 3]
    ranks([50, 20, 50, 10])   ->  [3, 2, 3, 1]     (both 50s have rank 3)
    ranks([7, 7, 7])          ->  [1, 1, 1]
    ranks([-5, 100, -5, 0])   ->  [1, 3, 1, 2]
    ranks([])                 ->  []

Constraints
-----------
0 <= len(nums) <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n log n) time, O(n) extra space: sort once, then find each value's place without scanning for it.

Similar: LeetCode 1331
"""

from __future__ import annotations

# >>> HIDE
import bisect

HINTS = [
    "The rank of a value is 1 + the number of different values smaller than it. Counting those with a loop for "
    "every value is O(n^2). Sort first, once, outside any loop.",
    "Equal values share a rank, so sort the different values only: `distinct = sorted(set(nums))`. A value's "
    "rank is then its position in `distinct`, plus 1.",
    "Do not find that position with `distinct.index(x)`: that is a scan, O(n) for every value. The list is "
    "sorted, so `bisect.bisect_left(distinct, x)` finds it in O(log n).",
    "`return [bisect.bisect_left(distinct, x) + 1 for x in nums]`. A dict built in one pass over `distinct` "
    "(value -> rank) works as well.",
]
# <<< HIDE


def ranks(nums: list[int]) -> list[int]:
    # >>> SOLUTION
    distinct = sorted(set(nums))  # sort once: O(n log n). sorted() builds a new list, so nums is untouched
    # In a sorted list without repeats, the position of a value is the number of smaller values.
    return [bisect.bisect_left(distinct, x) + 1 for x in nums]  # O(log n) per value
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) for the sort, then n binary searches of O(log n) each: O(n log n) time, O(n) space.
# The twist: the sorted order is needed for the ranks, but the answer must be in the ORIGINAL order. So the
#   input is never sorted in place: a sorted copy is built on the side, and each original value is looked up
#   in it.
# Traps:
#   * `nums.sort()` changes the caller's list and loses the original order (and `nums = nums.sort()` is None).
#   * `distinct.index(x)` gives the right position with a linear scan: O(n) per value, O(n^2) in total.
#   * Sorting inside the loop: the sort is then paid n times.
#   * Forgetting `set`: with repeats in the sorted list, a rank would be left out after every repeated value.
# Without bisect: `rank = {v: r for r, v in enumerate(distinct, start=1)}` and `[rank[x] for x in nums]`.
#   The lookups are then O(1) on average; the sort still makes the total O(n log n).
# bisect_left or bisect_right? `distinct` has no repeats, so bisect_left gives the position of x itself;
#   bisect_right would give that position plus one (and then the `+ 1` must go).
# Follow-up: ranks where ties leave gaps (1, 2, 2, 4, as in sports). Search in `sorted(nums)`, with repeats:
#   bisect_left there counts all the smaller values, repeats included.
# <<< HIDE
