"""alg11 · 3Sum  (medium · 30 min)

Pattern: sort, fix one element, two pointers on the rest, skip duplicates     Similar: LeetCode 15
Why it matters: a classic that combines sorting, the alg10 walk and careful duplicate
handling. Most failed attempts are not about the idea but about duplicates: returning the same
triplet twice, or skipping a valid one. A clean dedup strategy is what is being assessed.

Problem
-------
Given a list of integers `nums`, return all distinct triplets [a, b, c] such that a, b and c
come from three different positions of nums and a + b + c == 0. Two triplets are the same if
they contain the same values (as multisets), so each must appear only once in the output.
The order of the triplets and the order inside each triplet do not matter.

Examples
--------
    three_sum([-2, 0, 1, 1, 2, -1])   ->  [[-2, 0, 2], [-2, 1, 1], [-1, 0, 1]]   (any order)
    three_sum([0, 0, 0, 0])           ->  [[0, 0, 0]]
    three_sum([1, 2, -4])             ->  []

Constraints
-----------
0 <= len(nums) <= 3000, -10^5 <= nums[i] <= 10^5.

Aim for
-------
O(n^2) time, O(1) extra space besides the sort and the output. No set of tuples to
deduplicate at the end (say why that is a weaker answer).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Sort first. Then for each index i, you need two elements AFTER i summing to -nums[i]: that is alg10 "
    "on nums[i+1:].",
    "Duplicates of the first element: skip i when nums[i] == nums[i-1]. Early exit: if nums[i] > 0, no "
    "triplet can start here or later.",
    "After recording a triplet, move both pointers inward, then keep moving lo while nums[lo] == nums[lo-1] "
    "so the same (b, c) pair is not recorded again.",
]
# <<< HIDE


def three_sum(nums: list[int]) -> list[list[int]]:
    # >>> SOLUTION
    a = sorted(nums)  # sorted copy: do not mutate the caller's list
    n = len(a)
    out: list[list[int]] = []
    for i in range(n - 2):
        if a[i] > 0:
            break  # smallest of the three is positive: the sum cannot be 0
        if i > 0 and a[i] == a[i - 1]:
            continue  # same first value as the previous i: same triplets again
        lo, hi = i + 1, n - 1
        while lo < hi:
            s = a[i] + a[lo] + a[hi]
            if s < 0:
                lo += 1
            elif s > 0:
                hi -= 1
            else:
                out.append([a[i], a[lo], a[hi]])
                lo += 1
                hi -= 1
                while lo < hi and a[lo] == a[lo - 1]:
                    lo += 1  # skip copies of the b we just used (c is then forced, so it dedups too)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) sort + O(n^2) for the n two-pointer walks = O(n^2). Extra space O(1)
#   besides the sorted copy (O(n)) and the output. Sorting in place would save the copy but
#   mutate the caller's list: ask whether that is allowed.
# Why the dedup works: triplets come out as (a <= b <= c) in sorted order. Skipping equal
#   first values means each distinct a is tried once. For a fixed a, once (b, c) is recorded,
#   c = -a - b is determined by b, so skipping equal b values is enough.
# The weaker answer: collect tuples in a set to dedup. It is correct and still O(n^2), but it
#   hides that you did not reason about duplicates, costs extra memory, and interviewers
#   usually push back. Fine as a first version if you say so.
# Hash-based alternative without sorting pointers: for each i, two-sum with a set on the rest:
#   O(n^2) time, O(n) space, and dedup is messier.
# Lower bound: 3Sum is conjectured to need ~n^2 time (the "3SUM-hard" problems in
#   computational geometry); do not look for O(n log n).
# Follow-ups:
#   * 3Sum closest (LeetCode 16): same walk, track the best |s - target|.
#   * 4Sum / kSum: recurse down to the two-pointer base case: O(n^(k-1)).
#   * Count triplets with sum < target (LeetCode 259): when s < target, all hi' in (lo, hi]
#     work, so add hi - lo and move lo.
# Related: alg10 (the inner walk), alg01 (hash-map two sum).
# <<< HIDE
