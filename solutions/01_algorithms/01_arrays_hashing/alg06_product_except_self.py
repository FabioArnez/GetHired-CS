"""alg06 · Product of Array Except Self  (medium · 20 min)

Pattern: prefix and suffix products (two passes)        Similar: LeetCode 238
Why it matters: the prefix/suffix decomposition ("everything to my left" times "everything to
my right") reappears in trapping rain water (alg13), candy distribution and many DP tricks.
The constraints (no division, O(1) extra space) are there to see if you find it.

Problem
-------
Given a list of integers `nums`, return a list `out` of the same length where out[i] is the
product of all elements of nums except nums[i]. Do not use division. Apart from the output
list, use only O(1) extra space. Do not modify `nums`.

Examples
--------
    product_except_self([2, 3, 4, 5])   ->  [60, 40, 30, 24]
    product_except_self([3, 0, 2, 4])   ->  [0, 24, 0, 0]
    product_except_self([-1, 2])        ->  [2, -1]

Constraints
-----------
2 <= len(nums) <= 10^5, -30 <= nums[i] <= 30.

Aim for
-------
O(n) time, two passes, O(1) extra space besides the output (reuse the output as the prefix buffer).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "out[i] = (product of everything left of i) * (product of everything right of i).",
    "Left products for every i take one left-to-right pass with a running product; right products take "
    "one right-to-left pass.",
    "Store the left products directly in `out`, then sweep from the right with a single running variable "
    "`suffix`, multiplying it into out[i] before updating suffix *= nums[i].",
]
# <<< HIDE


def product_except_self(nums: list[int]) -> list[int]:
    # >>> SOLUTION
    n = len(nums)
    out = [1] * n
    prefix = 1
    for i in range(n):
        out[i] = prefix  # product of nums[0 .. i-1]
        prefix *= nums[i]
    suffix = 1
    for i in range(n - 1, -1, -1):
        out[i] *= suffix  # times product of nums[i+1 .. n-1]
        suffix *= nums[i]
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space (two ints) besides the output list.
# Why not division (total product / nums[i])? It breaks with zeros: one zero makes every
#   other entry 0 and needs special casing, two zeros make everything 0, and dividing by zero
#   crashes. In fixed-width integers the total product can also overflow even when each answer
#   fits. Python ints never overflow, but say it anyway: the interviewer is often a C++/Java person.
# Order of operations is the classic bug: in each pass, WRITE out[i] from the running product
#   first, THEN fold nums[i] into it. Swapping the two lines includes nums[i] in its own product.
# Variant with two explicit arrays (left[i], right[i]) is O(n) extra space: fine as the first
#   answer, then optimise.
# Follow-ups:
#   * Also return how many zeros there are / handle the zero cases with division: count zeros,
#     product of non-zeros; 0 zeros -> P / x, 1 zero -> P only at the zero's position, 2+ -> all 0.
#   * Same trick for sums except self (trivial with subtraction) or max except self
#     (prefix max and suffix max: no inverse exists for max, so you need the two passes).
#   * Floating-point products of many probabilities: work in log space (sums of logs) to avoid
#     underflow; the prefix/suffix structure is unchanged.
# Related: alg13 (prefix/suffix maxima), alg08 (prefix sums), py04 (itertools.accumulate).
# <<< HIDE
