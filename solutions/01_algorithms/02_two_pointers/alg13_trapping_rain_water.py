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

# >>> HIDE
HINTS = [
    "Per cell: water[i] = min(max(heights[:i+1]), max(heights[i:])) - heights[i]. Computing the maxima "
    "naively for every i is O(n^2).",
    "Precompute left_max[i] and right_max[i] in two passes (running maxima): O(n) time, O(n) space.",
    "O(1) space: pointers lo and hi with running maxima left_max (of heights[..lo]) and right_max (of "
    "heights[hi..]). If left_max <= right_max, the water at lo is exactly left_max - heights[lo]: add it "
    "and move lo right. Otherwise do the same on the right side.",
]
# <<< HIDE


def trap(heights: list[int]) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(heights) - 1
    left_max = right_max = 0  # highest bar seen in heights[..lo] and heights[hi..]
    water = 0
    while lo <= hi:
        left_max = max(left_max, heights[lo])
        right_max = max(right_max, heights[hi])
        if left_max <= right_max:
            # Some bar on the right is at least left_max tall, so the true right maximum for
            # position lo is >= left_max: the level at lo is exactly left_max.
            water += left_max - heights[lo]
            lo += 1
        else:
            # Symmetric: the level at hi is exactly right_max.
            water += right_max - heights[hi]
            hi -= 1
    return water
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space. Each index is settled exactly once.
# The progression to narrate:
#   1. Formula per cell, O(n^2): for each i, scan left and right for the maxima.
#   2. Two arrays, O(n) time and space:
#        L = list(itertools.accumulate(h, max)); R = list(itertools.accumulate(h[::-1], max))[::-1]
#        water = sum(min(l, r) - x for l, r, x in zip(L, R, h))
#   3. Two pointers, O(1) space (the code above).
# Invariant for step 3: left_max is the exact maximum of heights[0..lo] and right_max the exact
#   maximum of heights[hi..n-1]. If left_max <= right_max, the maximum to the right of lo is
#   at least right_max >= left_max, so min(left max, right max) at lo equals left_max: we know
#   lo's water without knowing the rest. We always settle the side with the SMALLER maximum.
# Pitfalls: updating the running maximum AFTER adding water (you would subtract below zero);
#   `while lo < hi` instead of <= also works (the cell where the pointers meet is always a
#   tallest bar, so it holds no water), but be ready to justify whichever you write.
# Alternative: a monotonic decreasing stack that fills water layer by layer when a taller bar
#   arrives; O(n) time and space; a good bridge to the 04_stack group.
# Follow-ups:
#   * 2-D version (LeetCode 407, heights on a grid): a min-heap over the boundary, flooding
#     inward like Dijkstra; O(mn log(mn)).
#   * Streaming heights: you cannot settle cells until you know the right side; with the
#     stack approach you can report water as it becomes certain.
# Related: alg06 (prefix/suffix products), alg12 (container with most water, a different
#   problem), py04 (accumulate).
# <<< HIDE
