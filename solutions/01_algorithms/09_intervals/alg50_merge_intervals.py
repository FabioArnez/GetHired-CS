"""alg50 · Merge Intervals  (medium · 20 min)

Pattern: sort by start, then sweep and extend the last interval   Similar: LeetCode 56
Why it matters: the entry point of every interval question (calendar slots, time ranges
in logs, merging detected segments in audio or video, non-maximum suppression in 1-D).
It also tests two habits: sort first, and do not mutate the caller's data by accident.

Problem
-------
Implement `merge(intervals: list[list[int]]) -> list[list[int]]`. Each interval
[start, end] (start <= end) is CLOSED: it contains both endpoints, so [1, 4] and [4, 5]
overlap (they share the point 4) and merge into [1, 5], while [1, 2] and [3, 4] do not.
Return the union as a list of disjoint intervals sorted by start. The input can be in any
order and may be empty.

Do NOT modify `intervals` or the inner lists: build new lists for the output.

Examples
--------
    merge([[1, 3], [2, 6], [8, 10], [15, 18]])  ->  [[1, 6], [8, 10], [15, 18]]
    merge([[1, 4], [4, 5]])                     ->  [[1, 5]]
    merge([[4, 7], [1, 4]])                     ->  [[1, 7]]
    merge([])                                   ->  []

Constraints
-----------
0 <= len(intervals) <= 10^5; -10^9 <= start <= end <= 10^9.

Aim for
-------
O(n log n) time (the sort), O(n) for the output.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "If the intervals were sorted by start, which intervals could possibly overlap the one you "
    "are looking at?",
    "After sorting by start, an interval either overlaps the LAST merged interval "
    "(start <= last_end) or starts a new one: nothing earlier can matter.",
    "{{for s, e in sorted(intervals): if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e) "
    "else: out.append([s, e]). Note the max, and note the new list [s, e]. :: sort a copy; for each "
    "[s, e]: if out is not empty and s <= the end of its last interval, that end becomes max(end, "
    "e); otherwise append [s, e]. Note the max.}}",
]
# <<< HIDE


def merge(intervals: list[list[int]]) -> list[list[int]]:
    # >>> SOLUTION
    merged: list[list[int]] = []
    # sorted() returns a new list, so the caller's list keeps its order.
    for start, end in sorted(intervals, key=lambda iv: iv[0]):
        if merged and start <= merged[-1][1]:  # overlaps (or touches) the last merged interval
            # max, not end: [1, 10] followed by [2, 3] must stay [1, 10].
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])  # a NEW list: never alias the caller's inner list
    return merged
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) for the sort + O(n) sweep; O(n) extra space (the sorted copy and
#   the output). Sorting in place (intervals.sort()) saves memory but changes the caller's list.
#
# Why sorting works: after sorting by start, if interval i does not overlap the current merged
# block (start_i > block_end), no later interval can overlap the block either, since later
# starts are >= start_i > block_end. So each block is final as soon as we move on.
#
# Pitfalls:
#   * merged[-1][1] = end instead of max(...): breaks on nested intervals ([1, 10], [2, 3]).
#   * Aliasing: merged.append(interval) followed by merged[-1][1] = ... silently edits the
#     CALLER's inner list. In Python, a list inside a list is a reference, not a copy. The
#     tests check for this, because it is a real source of bugs in data pipelines.
#   * Closed vs half-open: with [start, end) semantics, touching intervals ([1, 4), [4, 5)) are
#     usually NOT merged: the test becomes start < last_end. Ask which one is meant.
#
# Follow-ups interviewers like:
#   * The intervals arrive one by one, or are already sorted? Insert into a sorted structure
#     (alg51 is the one-shot version: O(n) with no sort).
#   * Total length covered by the union? Sum end - start over the merged output.
#   * Too large to sort in memory? External sort by start, then the same single sweep, which
#     only needs the current block in memory.
#   * Remove the minimum number of intervals to make the rest disjoint (LeetCode 435)? Greedy:
#     sort by END and keep every interval that starts after the last kept end.
# Related: alg51 (insert into sorted intervals), alg52 (how many overlap at once), alg53 (two lists).
# <<< HIDE
