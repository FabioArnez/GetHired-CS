"""alg81 · Single Number and Counting Bits  (easy · 15 min)

Pattern: bit manipulation (XOR cancellation; DP on i >> 1)       Similar: LeetCode 136, 338
Why it matters: two short warm-ups that check you are fluent with bitwise operators. The
same shifts and masks show up in bitmask DP, bitsets, hashing, and packing low-bit
quantised weights into bytes.

Problem
-------
Write two functions.

  * single_number(nums) -> int
      Every value in the non-empty list `nums` appears exactly twice, except one value that
      appears exactly once. Return that value. Values may be negative.

  * count_bits(n) -> list[int]
      Return a list `bits` of length n + 1 where bits[i] is the number of 1s in the binary
      representation of i, for i = 0, 1, ..., n.

Examples
--------
    single_number([6, 2, 9, 2, 6])   ->  9
    single_number([-7, 3, 3])        ->  -7
    single_number([9])               ->  9
    count_bits(6)                    ->  [0, 1, 1, 2, 1, 2, 2]   0, 1, 10, 11, 100, 101, 110
    count_bits(0)                    ->  [0]

Constraints
-----------
1 <= len(nums) <= 3 * 10^4, |nums[i]| <= 3 * 10^4.  0 <= n <= 10^5.

Aim for
-------
single_number: O(n) time and O(1) extra space (no dict / Counter / set).
count_bits: O(n) total, reusing earlier answers (no per-number bit loop, no bin().count).
"""

from __future__ import annotations


def single_number(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError


def count_bits(n: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
