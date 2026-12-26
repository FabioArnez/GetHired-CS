"""lrun06 · Longest Climb  (easy · 15 min)

Lesson: Calls, loops and tracing by hand (learn/00_how_python_runs)
Kind: write it yourself.

Problem
-------
A climb is a stretch of neighbouring positions in which every value is strictly larger than the value just
before it. A single value on its own is a climb of length 1.

Return the length of the longest climb in `nums`. Return 0 for an empty list.

Examples
--------
    longest_climb([3, 4, 9, 2, 5])      ->  3     (3, 4, 9)
    longest_climb([5, 5, 5])            ->  1     (equal values do not climb)
    longest_climb([9, 7, 1, 2, 3, 4])   ->  4     (1, 2, 3, 4: a climb may end at the last position)
    longest_climb([6])                  ->  1
    longest_climb([])                   ->  0

Constraints
-----------
0 <= len(nums) <= 1000. Values are integers and may be negative.

Aim for
-------
One loop. Before you run the tests, trace your function by hand on [1, 2, 3] and on [5, 1], with one column
for every name that changes.

Similar: LeetCode 674
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Walk the list once and keep two numbers: the length of the climb that ends at the current position, and "
    "the best length seen so far.",
    "Position 0 has no value before it, so the loop starts at i = 1. Deal with the empty list first; after "
    "that, both numbers start at 1.",
    "If nums[i] > nums[i - 1] the current climb grows by 1; otherwise a new climb of length 1 starts. "
    "Compare with the best in every round, not only when a climb breaks.",
    "Trace [1, 2, 3] by hand. If your table ends with a best of 1 or 2, the climb that reaches the last "
    "position was never compared with the best.",
]
# <<< HIDE


def longest_climb(nums: list[int]) -> int:
    # >>> SOLUTION
    if not nums:
        return 0  # no values, no climb: the loop below could not tell this apart from a single value
    best = 1
    current = 1  # length of the climb that ends at the position visited last
    for i in range(1, len(nums)):  # first round is 1: position 0 has no left neighbour
        if nums[i] > nums[i - 1]:
            current += 1
        else:
            current = 1  # the climb is broken; nums[i] starts a new one
        if current > best:  # in every round, so that a climb which ends at the last position counts
            best = current
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: the loop carries two names from round to round, and the answer depends on the state after the
#   last round. That is exactly what a trace table shows. For [3, 4, 9, 2, 5]:
#       i   nums[i - 1]   nums[i]   current   best
#       1        3           4         2        2
#       2        4           9         3        3
#       3        9           2         1        3
#       4        2           5         2        3      -> returns 3
# Four bugs that tracing finds in a minute:
#   starting at i = 0 compares nums[0] with nums[-1], the last item: [5, 1] gives 2 where 1 is right;
#   updating `best` only in the `else` branch loses a climb that reaches the end: [1, 2, 3] gives 1;
#   forgetting the empty list returns 1 for [];
#   `>=` in place of `>` counts [5, 5, 5] as a climb of 3.
# Cost: one pass, one step per position, and two numbers of extra memory.
# An interviewer may ask next for the climb itself, not its length: remember the position where the best climb
#   ended, and slice nums[end - best + 1 : end + 1] when the loop is over. Check those two bounds by tracing.
# <<< HIDE
