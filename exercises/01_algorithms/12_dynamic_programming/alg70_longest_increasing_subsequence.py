"""alg70 · Longest Increasing Subsequence  (medium · 30 min)

Pattern: DP "ending at i" (O(n^2)), then patience sorting + binary search (O(n log n))
                                                                 Similar: LeetCode 300
Why it matters: a two-stage question. The O(n^2) DP tests whether you can define a state
("the best subsequence ENDING at i"); the O(n log n) follow-up tests whether you can find a
monotone invariant to binary-search on. Interviewers routinely ask "can you do better?".

Problem
-------
A subsequence keeps some elements of `nums` in their original order (not necessarily
contiguous). It is strictly increasing if every element is larger than the previous one.
Return the length of the longest strictly increasing subsequence (0 for an empty list).
Write it twice:

  * lis_length_dp(nums)    the O(n^2) dynamic programme.
  * lis_length_fast(nums)  the O(n log n) version (stretch goal: `bisect` is allowed).

Examples
--------
    lis_length_dp([5, 1, 6, 2, 7, 3, 8])  ->  4      e.g. 1, 2, 3, 8 or 5, 6, 7, 8
    lis_length_dp([4, 10, 4, 3, 8, 9])    ->  3      4, 8, 9
    lis_length_dp([7, 7, 7, 7])           ->  1      strictly increasing: equal values do not chain
    lis_length_dp([])                     ->  0
    (lis_length_fast returns the same values.)

Constraints
-----------
0 <= len(nums) <= 2 * 10^4 for lis_length_fast (2000 for lis_length_dp), values fit in
a 64-bit int.

Aim for
-------
lis_length_dp: O(n^2) time, O(n) space. lis_length_fast: O(n log n) time, O(n) space; the
tests time it on 20000 elements (an O(n^2) loop takes many seconds there).
"""

from __future__ import annotations


def lis_length_dp(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError


def lis_length_fast(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
