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


def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
