"""ltwo04 · Count the Triangles  (medium · 18 min)

Lesson: Two pointers: which one moves, and why it is safe (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
`lengths` holds the lengths of some sticks, in any order. Three sticks can be laid out as a triangle when the
two shorter ones together are strictly longer than the longest one. Return how many ways there are to choose
three sticks (three different positions of the list) that form a triangle.

Sticks are told apart by their position, so equal lengths at different positions are different sticks. Do not
change `lengths`.

Examples
--------
    count_triangles([4, 2, 3, 6])      ->  2     (2, 3, 4 and 3, 4, 6)
    count_triangles([3, 3, 3, 3])      ->  4     (any three of the four sticks)
    count_triangles([1, 2, 3])         ->  0     (1 + 2 is not longer than 3)
    count_triangles([10, 1, 1, 10])    ->  2     (each 1 with the two 10s)
    count_triangles([5, 9])            ->  0     (fewer than three sticks)

Constraints
-----------
0 <= len(lengths) <= 2000. Every length is an integer of at least 1.

Aim for
-------
O(n^2) time after sorting. Trying every triple is O(n^3): about 1.3 * 10^9 triples for n = 2000.

Similar: LeetCode 611
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Sort first. In sorted order, three positions lo < hi < k form a triangle exactly when "
    "`a[lo] + a[hi] > a[k]`: the two shorter sticks against the longest.",
    "Fix one position with a loop and run two pointers on the rest. Which one? Fix the LONGEST stick, at "
    "position k. Then the question about the stretch to its left is 'how many pairs have a sum greater than "
    "a[k]?', and a look at the two ends of that stretch can settle a whole position.",
    "Start with `lo, hi = 0, k - 1`. If `a[lo] + a[hi] > a[k]`: a[lo] is the SHORTEST partner of a[hi], so "
    "every position from lo to hi - 1 makes a triangle with hi and k. That is `hi - lo` triangles at once, "
    "and hi is finished: `hi -= 1`.",
    "Otherwise a[lo] is too short even with its longest partner a[hi], so lo is finished: `lo += 1`. Run "
    "this walk for every k from the last position down to 2 and add everything up.",
]
# <<< HIDE


def count_triangles(lengths: list[int]) -> int:
    # >>> SOLUTION
    a = sorted(lengths)  # a sorted copy: the caller's list stays as it is
    count = 0
    for k in range(len(a) - 1, 1, -1):  # fix one: the longest of the three
        lo, hi = 0, k - 1  # two pointers on the rest, the stretch to its left
        while lo < hi:
            if a[lo] + a[hi] > a[k]:
                # a[lo] is the shortest partner of a[hi]. If these two beat a[k], so does a[hi] with
                # every position from lo to hi - 1: hi - lo triangles, and hi is finished.
                count += hi - lo
                hi -= 1
            else:
                lo += 1  # too short even with its longest partner a[hi]: lo is finished
    return count
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) for the sort plus O(n^2) for n walks of at most n steps: O(n^2) in all. O(n) extra
#   space for the sorted copy.
# The twist: WHICH position to fix. With the longest stick fixed, the test is "sum of two > a fixed number",
#   and both moves pass the safety check. Fix the shortest stick i instead, and the test for the other two
#   becomes a[hi] - a[lo] < a[i], a question about a difference. When the two ends are too far apart, either
#   end could still be right with another partner, so closing in has no safe move.
# Only one of the three triangle conditions needs a test. After sorting, a[lo] <= a[hi] <= a[k], and every
#   length is at least 1, so a[lo] + a[k] > a[hi] and a[hi] + a[k] > a[lo] hold on their own.
# `>` and not `>=`: sticks of 1, 2 and 3 lie flat on each other and enclose nothing.
# Nothing is skipped for equal lengths, because sticks are counted by position. To LIST each distinct triple
#   of lengths once you would skip equal neighbours, and you could no longer count hi - lo answers in one step.
# Follow-ups:
#   * "Can any three sticks form a triangle?" After sorting, look at neighbours only: if any triple works, so
#     does some a[k - 2], a[k - 1], a[k]. O(n log n).
#   * The largest perimeter: the same neighbours, checked from the right end.
#   * Count the triples with a sum of at most a limit: fix the leftmost value and count pairs to its right,
#     as in ltwo02.
# <<< HIDE
