"""alg13 · Trapping Rain Water  (hard · 35 min)

Pattern: prefix/suffix maxima, then two pointers with running maxima       Similar: LeetCode 42
Why it matters: a famous "hard" that is really three steps of refinement: a per-cell formula,
O(n) with two precomputed arrays, then O(1) space with two pointers. Walking an interviewer
through that progression, with the invariant that justifies the last step, is the whole test.

Problem
-------
heights[i] >= 0 is the height of a bar of width 1 at position i. After rain, the water above
bar i reaches the level min(highest bar at or left of i, highest bar at or right of i), so it
holds that level minus heights[i] units (never negative). Return the total water held.

Examples
--------
    trap([3, 0, 2, 0, 4])       ->  7      (3 + 1 + 3 above the three inner bars)
    trap([1, 0, 3, 1, 0, 2])    ->  4
    trap([5, 4, 3])             ->  0      (water runs off a slope)
    trap([])                    ->  0

Constraints
-----------
0 <= len(heights) <= 10^5, 0 <= heights[i] <= 10^5.

Aim for
-------
First O(n) time with O(n) space (two arrays), then O(n) time with O(1) space (two pointers).
State the invariant that makes the two-pointer version correct.
"""

from __future__ import annotations


def trap(heights: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
