"""alg53 · Interval List Intersections  (medium · 25 min)

Pattern: two pointers over two sorted interval lists             Similar: LeetCode 986
Why it matters: merging two sorted streams is a pattern you will use for real: aligning
time ranges from two sensors, intersecting availability calendars, joining sorted posting
lists in retrieval. The skill is knowing which pointer to advance, and why.

Problem
-------
Implement `interval_intersection(first: list[list[int]], second: list[list[int]]) -> list[list[int]]`.
Each list holds CLOSED intervals [start, end] (start <= end), sorted by start and pairwise
disjoint within the list. Return the intersection of the two sets of points as a sorted
list of closed intervals. Intervals that only touch still intersect in a single point:
[1, 3] and [3, 5] give [3, 3]. Either list may be empty.

Examples
--------
    interval_intersection([[0, 2], [5, 10], [13, 23], [24, 25]],
                          [[1, 5], [8, 12], [15, 24], [25, 26]])
        ->  [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]
    interval_intersection([[1, 3], [5, 9]], [])    ->  []
    interval_intersection([[1, 7]], [[3, 10]])     ->  [[3, 7]]

Constraints
-----------
0 <= len(first), len(second) <= 10^4; endpoints fit in 32 bits.

Aim for
-------
O(m + n) time, no sorting. Comparing every pair is O(m * n).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The intersection of two closed intervals [a, b] and [c, d] is [max(a, c), min(b, d)] when "
    "that is non-empty. Which pairs can intersect at all?",
    "Walk both lists with one pointer each. After comparing the current pair, the interval that "
    "ENDS FIRST cannot intersect anything else in the other list: advance its pointer.",
    "while i < len(first) and j < len(second): lo = max(starts), hi = min(ends); if lo <= hi: "
    "append [lo, hi]; then i += 1 if first[i][1] < second[j][1] else j += 1.",
]
# <<< HIDE


def interval_intersection(first: list[list[int]], second: list[list[int]]) -> list[list[int]]:
    # >>> SOLUTION
    out: list[list[int]] = []
    i = j = 0
    while i < len(first) and j < len(second):
        lo = max(first[i][0], second[j][0])
        hi = min(first[i][1], second[j][1])
        if lo <= hi:  # closed intervals: lo == hi is a one-point intersection
            out.append([lo, hi])
        # Drop the interval that ends first: everything after it in the OTHER list starts later
        # than the current interval there, so it cannot reach back to overlap the dropped one.
        if first[i][1] < second[j][1]:
            i += 1
        else:
            j += 1
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(m + n) time (each step advances one pointer), O(1) extra space besides the output.
#
# Why advancing the earlier end is safe: say first[i] ends before second[j]. Any later interval
# second[j + 1:] starts after second[j] ends (disjoint, sorted), hence after first[i] ends too.
# So first[i] has no more partners. The same argument with the roles swapped covers the else
# branch (ties: advancing either one is fine).
#
# Pitfalls:
#   * Advancing by START instead of END: misses intersections when one long interval spans several.
#   * lo < hi instead of lo <= hi: drops one-point intersections such as [5, 5].
#   * Half-open intervals: then [lo, hi) is non-empty iff lo < hi. Say which semantics you use.
#
# Follow-ups interviewers like:
#   * Union of two sorted lists? Merge them by start (like merge sort's merge step), then run the
#     alg50 sweep: O(m + n).
#   * Free time common to everyone, given each person's sorted busy intervals (LeetCode 759)?
#     Merge all busy intervals (a heap over the k lists), then report the gaps.
#   * k lists instead of two? Intersect pairwise (the result only shrinks), or sweep all endpoints
#     with a counter and report where the counter equals k.
# Related: alg50 (merge), alg51 (insert), alg52 (count overlaps).
# <<< HIDE
