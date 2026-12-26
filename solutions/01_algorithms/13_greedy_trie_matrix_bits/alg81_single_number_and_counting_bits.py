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
single_number: O(n) time and O(1) extra space (no {{dict / Counter / set :: map or set}}).
count_bits: O(n) total, reusing earlier answers (no per-number bit loop, no bin().count).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "single_number: what is x ^ x? And x ^ 0? XOR is also commutative and associative.",
    "single_number: XOR all the numbers together. Every pair cancels to 0, leaving the lonely value.",
    "count_bits: i >> 1 is i with its last bit removed, and it is smaller than i, so its count is "
    "already known. The removed bit is i & 1.",
    "count_bits: bits[0] = 0 and bits[i] = bits[i >> 1] + (i & 1) for i = 1..n.",
]
# <<< HIDE


def single_number(nums: list[int]) -> int:
    # >>> SOLUTION
    acc = 0
    for x in nums:
        acc ^= x  # x ^ x = 0 and x ^ 0 = x, in any order: pairs cancel, the single value remains
    return acc
    # <<< SOLUTION


def count_bits(n: int) -> list[int]:
    # >>> SOLUTION
    bits = [0] * (n + 1)
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)  # i >> 1 drops the last bit; (i & 1) is that bit
    return bits
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: single_number O(n) time, O(1) space. count_bits O(n) time, O(n) for the output.
#
# Negative numbers in Python: ints have unbounded width and behave like two's complement with
#   infinitely many sign bits, so x ^ x == 0 and 0 ^ x == x still hold for negative x.
#   In C or Java the same code works with fixed-width ints. (Beware only when you need an
#   explicit bit count of a negative number: mask it first, e.g. x & 0xFFFFFFFF.)
#
# Useful identities (say them out loud):
#   x & 1           last bit (odd?)                  x >> 1        floor(x / 2)
#   x & (x - 1)     x with its lowest set bit cleared (Brian Kernighan: loop it to count bits, LeetCode 191)
#   x & -x          only the lowest set bit           1 << k        the k-th bit as a mask
#   (x >> k) & 1    test bit k                        x | (1 << k)  set bit k
#   Python 3.10+:   x.bit_count() is popcount;        x.bit_length() = floor(log2 x) + 1 (x > 0).
#
# Another count_bits recurrence: bits[i] = bits[i & (i - 1)] + 1 (clear the lowest set bit).
#
# Follow-ups interviewers ask:
#   * Every value appears THREE times except one (LeetCode 137)?  Count each bit position
#     modulo 3 (32 counters), or the two-variable state machine (ones, twos).
#   * TWO values appear once (LeetCode 260)?  x = XOR of all = a ^ b != 0. Pick one bit where
#     they differ, low = x & -x, and XOR the two groups (num & low) separately.
#   * Missing number in 0..n (LeetCode 268)?  XOR all indices and values; or n(n+1)/2 - sum.
#   * Why not a Counter?  It is O(n) extra memory; the XOR solution is O(1). Say both.
# Related: alg62 (subsets as bitmasks), alg75 (bitset subset sums), alg93 (reverse bits; add
# with XOR and carries).
# <<< HIDE
