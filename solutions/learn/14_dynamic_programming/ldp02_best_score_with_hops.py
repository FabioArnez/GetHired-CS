"""ldp02 · Best Score with Hops of 2 or 3  (medium · 15 min)

Lesson: From recursion to a table (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
A token stands on cell 0 of a row of numbers and has to finish on the last cell. Every hop moves it forward by
exactly 2 or exactly 3 cells. The score of a trip is the sum of the numbers on the cells the token stands on,
cell 0 and the last cell included. The numbers may be negative.

Return the best score of a trip from cell 0 to the last cell, or `None` if no trip ends on the last cell.

Examples
--------
    best_hop_score([5, 9, 2, 4])               ->  9      one hop of 3: 5 + 4
    best_hop_score([1, 8, -3, 2, 6])           ->  4      0 -> 2 -> 4: 1 - 3 + 6 (the 8 can never be collected)
    best_hop_score([2, 7, 5, -4, 1, 6, 3])     ->  11     0 -> 2 -> 4 -> 6: 2 + 5 + 1 + 3
    best_hop_score([-1, -1, -5, -2, -3, -1])   ->  -4     0 -> 3 -> 5: the trip must still be made
    best_hop_score([7])                        ->  7      the token is there already
    best_hop_score([7, 3])                     ->  None   the last cell is cell 1, and no hop has length 1

Constraints
-----------
1 <= len(cells) <= 10^5, every number is a whole number between -10^4 and 10^4.

Aim for
-------
O(n) time with a loop that fills a list. The tests use a row of 100 000 cells: a recursion with a memory would
need a chain of calls far deeper than Python allows.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Write the sentence first: best[i] is the best score of a trip from cell 0 that ends on cell i. "
    "Where can the token have stood one hop before cell i?",
    "On cell i - 2 or on cell i - 3. So best[i] is cells[i] plus the larger of those two cells. Test i >= 3 "
    "before you read best[i - 3]: for i = 2 it would be best[-1], the last cell, and Python would not complain.",
    "Cell 1 can never be reached. Give a cell without a trip the value float('-inf'): it loses every max, and "
    "a number added to it leaves it at minus infinity, so cells that depend only on it stay unreachable too.",
    "Start with best[0] = cells[0] and every other cell at minus infinity, fill from i = 2 upwards, and at the "
    "end return None if the last cell is still minus infinity.",
]
# <<< HIDE


def best_hop_score(cells: list[int]) -> int | None:
    # >>> SOLUTION
    no_trip = float("-inf")  # the value of a cell that no trip reaches: it can never win a max
    n = len(cells)
    best = [no_trip] * n  # best[i]: the best score of a trip from cell 0 that ends on cell i
    best[0] = cells[0]  # it starts on cell 0
    for i in range(2, n):  # left to right; cell 1 stays unreachable
        before = best[i - 2]  # the last hop had length 2 ...
        if i >= 3 and best[i - 3] > before:
            before = best[i - 3]  # ... or length 3
        best[i] = before + cells[i]
    return None if best[n - 1] == no_trip else best[n - 1]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space; three variables would do, because a cell reads only cells i - 2 and i - 3.
# The five questions: best[i] is the best score of a trip that ends on cell i; it needs best[i - 2] and
#   best[i - 3]; it starts with best[0] = cells[0]; it is filled from left to right; the answer is the last cell.
# The twist is the cell with no trip. A 0 there would be wrong: with negative numbers around, 0 can win the
#   max and the function would report a trip that does not exist. Minus infinity never wins, and it survives
#   an addition, so "unreachable" spreads by itself to every cell that depends only on unreachable cells.
#   Here that is only cell 1: every cell from 2 on can be reached with hops of 2 and 3.
# The other trap is `best[i - 3]` for i = 2: Python reads best[-1], the last cell, without an error.
# With plain numbers in every reachable cell the result stays an int: minus infinity is a float, but it is
#   only ever returned as None.
# Why not always take the larger neighbour and hop there (greedy)? A good cell now can force a bad one later;
#   the table keeps the best score for every cell, so no choice is made too early.
# <<< HIDE
