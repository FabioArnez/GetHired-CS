"""alg64 · Combination Sum  (medium · 25 min)

Pattern: backtracking with reuse + pruning on sorted input      Similar: LeetCode 39
Why it matters: adds the two ideas that make backtracking practical: controlling which
choices are allowed next (reuse, but no reordered duplicates) and pruning branches that
cannot succeed. It is also the enumeration twin of the coin-change DP (alg69).

Problem
-------
Given a list `candidates` of distinct positive integers and a positive integer `target`,
return every combination of candidates whose sum is `target`. A candidate may be used any
number of times. Two combinations are the same if they use the same numbers the same
number of times (i.e. they are equal as multisets): report each such combination once.
Return a list of lists; the order of the combinations and of the numbers inside each
combination does not matter. Do not modify `candidates`.

Examples
--------
    combination_sum([3, 4, 5, 7], 10)  ->  [[3, 3, 4], [3, 7], [5, 5]]      (any order)
    combination_sum([2, 5], 9)         ->  [[2, 2, 5]]
    combination_sum([4, 6], 5)         ->  []

Constraints
-----------
1 <= len(candidates) <= 30, 1 <= candidates[i] <= 40 (distinct), 1 <= target <= 40.

Aim for
-------
Backtracking that never generates the same multiset twice (no dedup with a set afterwards),
and prunes as soon as the running sum would exceed `target`.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "To avoid producing both [3, 4, 3] and [3, 3, 4], build every combination in non-decreasing "
    "order of candidate index: once you move past a candidate you never come back to it.",
    "backtrack(start, remaining): try candidates[i] for i >= start. Recurse with i (not i + 1), "
    "because the same candidate may be used again.",
    "Sort the candidates first: when candidates[i] > remaining, every later one is too big as well, "
    "so `break` instead of `continue`. Record a copy of path when remaining == 0.",
]
# <<< HIDE


def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    # >>> SOLUTION
    cands = sorted(candidates)  # sorted copy: enables the early `break` below, input untouched
    out: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            out.append(path.copy())
            return
        for i in range(start, len(cands)):
            c = cands[i]
            if c > remaining:
                break  # prune: sorted, so every later candidate overshoots too
            path.append(c)  # choose
            backtrack(i, remaining - c)  # explore; `i` (not i + 1) allows reusing c
            path.pop()  # un-choose

    backtrack(0, target)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why `start` kills duplicates: every multiset has exactly one non-decreasing arrangement,
#   and the recursion only builds non-decreasing index sequences. So each multiset is found
#   exactly once, without a `seen` set.
#
# Complexity: exponential, and it has to be in the worst case because the number of answers
#   can be exponential in target. A useful bound: the recursion depth is at most
#   target / min(candidates), and each node branches at most len(candidates) ways, so
#   O(k^(T/m + 1)) nodes, plus O(T/m) to copy each answer. Pruning with the sorted `break`
#   makes the real count far smaller. The honest interview phrasing is "output-sensitive:
#   proportional to the size of the search tree, which pruning keeps close to the answers".
#
# Common bugs:
#   * backtrack(i + 1, ...): forbids reuse, so [3, 3, 4] is missed.
#   * backtrack(0, ...): allows going back, so [3, 3, 4], [3, 4, 3], [4, 3, 3] all appear.
#   * Recursing with a negative `remaining` and only checking == 0: correct but unpruned and slow.
#   * Sorting `candidates` in place: mutates the caller's list (use sorted()).
#
# Follow-ups interviewers ask:
#   * Each candidate used at most once, duplicates in input (LeetCode 40)?  Sort, recurse with
#     i + 1, and skip `i > start and cands[i] == cands[i - 1]`.
#   * Exactly k numbers from 1..9 (LeetCode 216)?  Add a length check and prune on len(path).
#   * Only the NUMBER of combinations?  Do not enumerate: DP over amounts,
#     ways[a] += ways[a - c] with the coin loop OUTSIDE the amount loop (LeetCode 518).
#     Putting the amount loop outside counts ordered sequences instead (LeetCode 377).
#   * The fewest numbers summing to target?  That is coin change (alg69), again a DP.
# Related: alg62 (subsets), alg69 (coin change), alg75 (partition / subset sum).
# <<< HIDE
