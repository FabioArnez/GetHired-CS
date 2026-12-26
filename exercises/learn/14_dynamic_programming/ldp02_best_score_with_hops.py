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


def best_hop_score(cells: list[int]) -> int | None:
    # TODO: your code here
    raise NotImplementedError
