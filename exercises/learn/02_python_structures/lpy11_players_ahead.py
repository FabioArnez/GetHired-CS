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


def players_ahead(scores: list[int], new: int) -> int:
    # 1. Set the range: give `lo` and `hi` their starting values. The answer is somewhere from lo to hi,
    #    both included.
    # TODO: your code here
    raise NotImplementedError
    while lo < hi:  # 2. loop while more than one answer is possible
        mid = (lo + hi) // 2  # 3. look at the middle
        # 4. Throw away a half. Whichever branch runs, the range must get smaller.
        # TODO: your code here
        raise NotImplementedError
    return lo  # 5. lo == hi: the number of scores ahead of `new`
