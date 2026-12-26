"""alg63 · Permutations  (medium · 20 min)

Pattern: backtracking with a `used` array                      Similar: LeetCode 46
Why it matters: the second backtracking shape. Subsets pick a set (order irrelevant);
permutations pick an order, so every unused element is a candidate at every level. The same
skeleton enumerates orderings in brute-force planning and scheduling baselines.

Problem
-------
Given a list `nums` of distinct integers, return all orderings (permutations) of it as a
list of lists. Each permutation appears exactly once; the order of the permutations does
not matter. The empty list has exactly one permutation, the empty one: return [[]].
Do not modify `nums`, and do not use {{itertools.permutations :: `next_permutation` :: a library for it}} (the tests use it as the
reference).

Examples
--------
    permutations([1, 2, 3])  ->  [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    permutations([0, 1])     ->  [[0, 1], [1, 0]]
    permutations([7])        ->  [[7]]

Constraints
-----------
0 <= len(nums) <= 8, the values are distinct integers.

Aim for
-------
O(n * n!) time (optimal: n! permutations of length n to write out), O(n) extra space
besides the output. Checking membership with `x in path` works but costs O(n) per check:
use a boolean `used` list.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Draw the recursion tree: level k chooses which element goes in position k. Which elements are "
    "allowed at that level?",
    "Any element not already in the current path. Track that with a boolean list `used`.",
    "backtrack(): if len(path) == n: record a copy of path; else for each i with not used[i]: mark "
    "used, append, recurse, pop, unmark.",
]
# <<< HIDE


def permutations(nums: list[int]) -> list[list[int]]:
    # >>> SOLUTION
    n = len(nums)
    out: list[list[int]] = []
    path: list[int] = []
    used = [False] * n  # used[i]: nums[i] is already somewhere in `path`

    def backtrack() -> None:
        if len(path) == n:  # a leaf: every position is filled
            out.append(path.copy())
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True  # choose
            path.append(nums[i])
            backtrack()  # explore
            path.pop()  # un-choose: undo BOTH pieces of state
            used[i] = False

    backtrack()
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: n! leaves, each copied in O(n) -> O(n * n!) time. The internal nodes add
#   n!/1! + n!/2! + ... <= e * n! more, so the leaves dominate. O(n) stack + path + used.
#   Scale: 8! = 40320, 10! = 3.6 million, 12! = 479 million. In Python, n = 10 is about the limit.
#
# Common bugs:
#   * Forgetting `used[i] = False` after the recursive call: later branches think the element
#     is taken and you get far fewer than n! results.
#   * Appending `path` instead of `path.copy()`.
#   * Using `x in path` is O(n) per check: fine for n <= 8, but say why a `used` list is better.
#
# Alternative (no `used` list): swap-based, in place.
#     def backtrack(k):
#         if k == n: out.append(arr.copy()); return
#         for i in range(k, n):
#             arr[k], arr[i] = arr[i], arr[k]    # choose arr[i] for position k
#             backtrack(k + 1)
#             arr[k], arr[i] = arr[i], arr[k]    # un-choose
#   Work on arr = nums.copy() so the input is untouched.
#
# Follow-ups interviewers ask:
#   * Duplicates in nums (LeetCode 47)?  Sort; at each level skip i when
#     nums[i] == nums[i - 1] and not used[i - 1] (use equal values in a fixed order).
#   * Next permutation in lexicographic order, in place (LeetCode 31)?  Find the rightmost i
#     with a[i] < a[i + 1], swap a[i] with the rightmost larger element, reverse a[i + 1:]. O(n).
#   * The k-th permutation without generating all (LeetCode 60)?  Factorial number system:
#     the first element is sorted_rest[(k - 1) // (n - 1)!], and so on.
#   * Brute-force TSP over permutations is O(n!); DP over subsets (Held-Karp) is O(n^2 2^n).
# Related: alg62 (subsets), alg64 (combination sum).
# <<< HIDE
