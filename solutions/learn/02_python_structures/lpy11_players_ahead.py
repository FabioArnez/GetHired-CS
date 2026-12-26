"""lpy11 · Players Ahead on the Leaderboard  (easy · 8 min)

Lesson: Sorting and binary search (learn/02_python_structures)
Kind: complete the missing lines. The loop is given.

Problem
-------
`scores` is a leaderboard sorted from the HIGHEST score down to the lowest. Equal scores are allowed. Return
how many scores are strictly greater than `new`. That number is also the index at which `new` would enter the
board, in front of any scores equal to it.

The loop is the binary search of the lesson. The list runs downwards here, so decide again which half can be
thrown away.

Examples
--------
    players_ahead([90, 80, 80, 60], 85)  ->  1
    players_ahead([90, 80, 80, 60], 80)  ->  1     (equal scores are not ahead)
    players_ahead([90, 80, 80, 60], 95)  ->  0
    players_ahead([90, 80, 80, 60], 10)  ->  4     (everybody is ahead)
    players_ahead([], 50)                ->  0

Aim for
-------
O(log n) time, O(1) extra space. Do not walk along the list one score at a time.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Part 1: the answer can be any number from 0 (nobody is ahead) to len(scores) (everybody is ahead). "
    "Both ends must be inside the starting range.",
    "Part 1 is `lo, hi = 0, len(scores)`. With `hi = len(scores) - 1` the function could never answer "
    "'everybody is ahead'.",
    "Part 4: if `scores[mid] > new`, then mid is ahead, and so is everything to its left, because the list "
    "runs downwards. The answer is to the right of mid: `lo = mid + 1`.",
    "Otherwise `scores[mid]` is not ahead, so mid itself could be the answer: `hi = mid`. Both branches make "
    "the range smaller, so the loop ends.",
]
# <<< HIDE


def players_ahead(scores: list[int], new: int) -> int:
    # 1. Set the range: give `lo` and `hi` their starting values. The answer is somewhere from lo to hi,
    #    both included.
    # >>> SOLUTION
    lo, hi = 0, len(scores)
    # <<< SOLUTION
    while lo < hi:  # 2. loop while more than one answer is possible
        mid = (lo + hi) // 2  # 3. look at the middle
        # 4. Throw away a half. Whichever branch runs, the range must get smaller.
        # >>> SOLUTION
        if scores[mid] > new:
            lo = mid + 1  # mid is ahead, and so is everything to its left: the answer is to the right
        else:
            hi = mid  # mid is not ahead: it could be the answer, so keep it
        # <<< SOLUTION
    return lo  # 5. lo == hi: the number of scores ahead of `new`


# >>> HIDE
# Notes
# -----
# Complexity: the range halves every round: O(log n) time, O(1) space. A million scores need about 20 looks.
# The twist: the list is sorted downwards, so the test flips. In the lesson's loop "too small" (`< target`)
#   sent the search to the right. Here "still ahead" (`> new`) does.
# A way to think that works for any binary search: the positions answer a yes/no question ("is this score
#   ahead of new?") with yes, yes, ..., yes, no, no, ..., no. The loop finds the first "no".
# Classic bugs:
#   * `hi = len(scores) - 1`: the answer len(scores) is then unreachable, so a `new` below every score gets a
#     result that is one too small.
#   * `lo = mid` instead of `lo = mid + 1`: when hi == lo + 1, mid equals lo and the loop never ends.
#   * `hi = mid - 1`: throws away a position that could be the answer.
#   * `lo += 1` instead of `lo = mid + 1`: correct, but it walks along the list, O(n).
# With the library: bisect works on ascending lists only, so it needs a key that turns the order round:
#   `bisect.bisect_left(scores, -new, key=lambda s: -s)` (Python 3.10 or later).
# <<< HIDE
