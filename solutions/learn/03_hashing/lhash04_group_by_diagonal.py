"""lhash04 · Group Points by Diagonal  (easy · 15 min)

Lesson: Counting and grouping (learn/03_hashing)
Kind: write it yourself.

Problem
-------
Each point is a tuple `(row, col)` of integers on a grid. Two points share a diagonal when you can get from
one to the other by repeating the step "one row down and one column to the right" (or by repeating that step
backwards). So (0, 0), (2, 2) and (5, 5) share a diagonal, and so do (0, 2) and (1, 3). The other slanting
direction does not count: (2, 0) and (0, 2) are on different diagonals.

Return the points split into groups: a list with one list for every diagonal that holds at least one point.
Every point of the input appears in exactly one group, and a point that occurs twice in the input appears
twice in its group. The groups may come in any order, and so may the points inside a group.

Examples
--------
    group_by_diagonal([(0, 0), (1, 3), (2, 2), (0, 2), (5, 5)])
        ->  [[(0, 0), (2, 2), (5, 5)], [(1, 3), (0, 2)]]      (any order)
    group_by_diagonal([(2, 0), (0, 2)])   ->  [[(2, 0)], [(0, 2)]]
    group_by_diagonal([(3, 1), (3, 1)])   ->  [[(3, 1), (3, 1)]]
    group_by_diagonal([])                 ->  []

Constraints
-----------
0 <= len(points) <= 10^5. Rows and columns are integers and may be negative.

Aim for
-------
O(n) time, O(n) extra space, one pass. Do not compare points with each other.
"""

from __future__ import annotations

# >>> HIDE
from collections import defaultdict

HINTS = [
    "Write down a few points that share a diagonal, such as (0, 2), (1, 3) and (2, 4). What do they all "
    "have in common that (2, 0) does not have?",
    "One step down and to the right adds 1 to the row and 1 to the column, so `row - col` never changes "
    "along a diagonal. That is a key you can compute from one point alone.",
    "The memory maps that key to the points that share it: `groups = defaultdict(list)`, then "
    "`groups[r - c].append((r, c))` for every point.",
    "Return the lists and drop the keys: `list(groups.values())`.",
]
# <<< HIDE


def group_by_diagonal(points: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    # >>> SOLUTION
    groups: defaultdict[int, list[tuple[int, int]]] = defaultdict(list)  # row - col -> points on that diagonal
    for r, c in points:
        groups[r - c].append((r, c))  # a step down-right adds 1 to both, so r - c stays the same
    return list(groups.values())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (the key costs O(1) per point), O(n) space: every point is stored once.
# The twist: the key is not a part of the item, as a row or a first letter would be. It is computed
#   from both parts. The question that finds it is the usual one: what do all members of a group
#   have in common, and can I work it out from one member alone?
# `col - row` is an equally good key. For the other slanting direction (down and to the left) the
#   row goes up while the column goes down, so the thing that stays the same is `row + col`.
# The slow way keeps a list of groups and compares each new point with one member of every group:
#   O(n * g) for g groups, which is O(n^2) when most points sit on their own diagonal.
# Negative coordinates need no special care: the difference of two integers is an integer, and
#   integers are hashable.
# <<< HIDE
