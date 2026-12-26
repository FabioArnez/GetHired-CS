"""alg62 · Subsets  (medium · 20 min)

Pattern: backtracking (choose -> explore -> un-choose)          Similar: LeetCode 78
Why it matters: the smallest complete backtracking problem. Once the choose / explore /
un-choose rhythm is automatic here, permutations, combination sums and grid searches are
small variations. Interviewers also use it to check that you can reason about output size.

Problem
-------
Given a list `nums` of distinct integers, return every subset of it (the power set) as a
list of lists. Each subset must appear exactly once, and the empty subset is included.
Neither the order of the subsets nor the order of the elements inside a subset matters.
Do not modify `nums`.

Examples
--------
    subsets([1, 2, 3])  ->  [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]   (any order)
    subsets([0])        ->  [[], [0]]
    subsets([])         ->  [[]]

Constraints
-----------
0 <= len(nums) <= 16, the values are distinct integers.

Aim for
-------
O(n * 2^n) time. That is optimal: there are 2^n subsets and writing them out costs about
n/2 per subset. Write the recursive backtracking version; be ready to describe the
iterative and the bitmask versions too.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Every element is either in the subset or not: two choices, n times. How many subsets is that?",
    "Grow ONE shared list `path` as you recurse and record a copy of it at every node of the recursion "
    "tree (not only at the leaves).",
    "backtrack(start): {{out.append(path.copy()) :: out.push_back(path), which copies it :: "
    "out.push(path.clone())}}; for i in range(start, n): path.append(nums[i]); backtrack(i + 1); "
    "path.pop().",
]
# <<< HIDE


def subsets(nums: list[int]) -> list[list[int]]:
    # >>> SOLUTION
    out: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int) -> None:
        out.append(path.copy())  # every node of the recursion tree is a subset; copy, do not alias
        for i in range(start, len(nums)):
            path.append(nums[i])  # choose nums[i]
            backtrack(i + 1)  # explore: only LATER elements, so {1, 2} is never rebuilt as {2, 1}
            path.pop()  # un-choose, so the next iteration starts from the same path

    backtrack(0)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: 2^n subsets, each copied in O(n) -> O(n * 2^n) time. Extra space besides the
#   output: O(n) for the recursion stack and `path`.
#
# The recursion tree for [1, 2, 3] (each node is recorded):
#     []
#     +-- [1] --- [1,2] --- [1,2,3]
#     |      \--- [1,3]
#     +-- [2] --- [2,3]
#     +-- [3]
#
# Common bugs:
#   * out.append(path) without .copy(): every entry is the SAME list object, which is empty
#     at the end, so you return 2^n empty lists.
#   * Looping from 0 instead of `start`: you build [1, 2] and [2, 1] (duplicates), and the
#     recursion never ends if you also forget that an element can be used only once.
#
# Two other ways to say it out loud:
#   * Iterative doubling: out = [[]]; for x in nums: out += [s + [x] for s in out].
#   * Bitmask: subset number `mask` in range(1 << n) contains nums[i] iff (mask >> i) & 1.
#     This bijection between subsets and n-bit integers is the basis of bitmask DP.
#
# Follow-ups interviewers ask:
#   * nums has duplicates (LeetCode 90)?  Sort, then in the loop skip
#     `i > start and nums[i] == nums[i - 1]`: at one tree level, pick each value only once.
#   * Only subsets of size k (combinations, LeetCode 77)?  Record only when len(path) == k,
#     and prune when too few elements remain: stop if n - i < k - len(path).
#   * Can you beat O(n 2^n)?  No, not when you must output them all: the output is that big.
#     If you only need a count or a best subset, switch to DP (see alg75).
#   * Memory for n = 30?  2^30 lists will not fit: turn backtrack into a generator (yield).
# Related: alg63 (permutations), alg64 (combination sum), alg75 (subset sums by DP).
# <<< HIDE
