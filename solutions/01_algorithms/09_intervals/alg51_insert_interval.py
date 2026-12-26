"""alg51 · Insert an Interval  (medium · 25 min)

Pattern: one linear sweep in three phases (before / overlapping / after)   Similar: LeetCode 57
Why it matters: exploiting an input that is ALREADY sorted instead of re-sorting. The
three-phase loop is a clean way to structure the boundary conditions, which is where
interval code usually breaks.

Problem
-------
Implement `insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]`.
`intervals` is sorted by start and its intervals are pairwise disjoint. Insert
`new_interval`, merging it with every interval it overlaps, and return the result, still
sorted and disjoint.

Intervals are CLOSED ([1, 2] and [2, 3] overlap at the point 2 and merge; [1, 2] and
[3, 4] do not). Do NOT modify the inputs; build new lists for the output.

Examples
--------
    insert([[1, 3], [6, 9]], [2, 5])                            ->  [[1, 5], [6, 9]]
    insert([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]) ->  [[1, 2], [3, 10], [12, 16]]
    insert([], [5, 7])                                          ->  [[5, 7]]
    insert([[1, 5]], [2, 3])                                    ->  [[1, 5]]

Constraints
-----------
0 <= len(intervals) <= 10^5; all endpoints fit in 32 bits; start <= end everywhere.

Aim for
-------
O(n) time: no sorting (the input is already sorted).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Appending new_interval and calling a merge routine works in O(n log n). The list is already "
    "sorted: can you do it in one pass?",
    "Every existing interval falls into one of three groups: it ends before the new one starts, "
    "it overlaps the new one, or it starts after the new one ends.",
    "Phase 1: copy intervals with end < new_start. Phase 2: while start <= new_end, widen "
    "new_start = min(...), new_end = max(...). Append the widened interval. Phase 3: copy the rest.",
]
# <<< HIDE


def insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]:
    # >>> SOLUTION
    new_start, new_end = new_interval
    out: list[list[int]] = []
    i, n = 0, len(intervals)

    # 1) Entirely to the left: ends before the new interval starts (strict: touching merges).
    while i < n and intervals[i][1] < new_start:
        out.append(list(intervals[i]))  # list(...) copies, so the output never aliases the input
        i += 1

    # 2) Overlapping: starts no later than the new interval ends. Absorb it.
    while i < n and intervals[i][0] <= new_end:
        new_start = min(new_start, intervals[i][0])
        new_end = max(new_end, intervals[i][1])
        i += 1
    out.append([new_start, new_end])

    # 3) Entirely to the right.
    out.extend(list(iv) for iv in intervals[i:])
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) output. Finding the phase boundaries with binary search (bisect
#   on starts/ends) makes the search O(log n), but building the output list is still O(n).
#
# Why phase 2's condition is enough: after phase 1, every remaining interval ends at or after
# new_start. So it overlaps the (growing) new interval exactly when it starts at or before
# new_end. Since the list is sorted by start, the overlapping ones are contiguous.
#
# Pitfalls:
#   * Off-by-one on touching intervals: with closed intervals use end < new_start (strict) in
#     phase 1 and start <= new_end in phase 2. Half-open intervals flip both.
#   * Forgetting to append the new interval when nothing overlaps (or when intervals is empty).
#   * Returning the caller's inner lists (aliasing), then someone mutates the output.
#
# Follow-ups interviewers like:
#   * Many insertions (a calendar)? Keep a balanced BST / SortedList keyed by start and merge with
#     the neighbours: O(log n + number merged) per insert. (LeetCode 715, Range Module.)
#   * Remove an interval instead? Same three phases; phase 2 keeps the parts of each overlapping
#     interval that stick out on the left and right.
#   * Can I book [s, e) without a double booking (LeetCode 729)? Find the neighbours by bisect and
#     check the two overlaps.
# Related: alg50 (merge unsorted intervals), alg53 (two sorted lists at once).
# <<< HIDE
