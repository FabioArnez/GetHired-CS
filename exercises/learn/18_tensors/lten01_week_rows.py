"""lten01 · One Row per Week and Shop  (easy · 8 min)

Lesson: From arrays to tensors (learn/18_tensors)
Kind: complete the missing lines.

Problem
-------
`takings` has shape (shops, days): what every shop took on every day. The number of days is a multiple of 7, and day 0
is a Monday.

Return a tensor of shape (weeks * shops, 7) with one row per week and shop, Monday to Sunday. The rows are sorted by
week: first week 0 of every shop, in the order of the shops, then week 1 of every shop, and so on.

Examples
--------
    takings = [[ 1,  2,  3,  4,  5,  6,  7,    8,  9, 10, 11, 12, 13, 14],       2 shops, 2 weeks
               [21, 22, 23, 24, 25, 26, 27,   28, 29, 30, 31, 32, 33, 34]]

    week_rows(takings)  ->  [[ 1,  2,  3,  4,  5,  6,  7],       week 0, shop 0
                             [21, 22, 23, 24, 25, 26, 27],       week 0, shop 1
                             [ 8,  9, 10, 11, 12, 13, 14],       week 1, shop 0
                             [28, 29, 30, 31, 32, 33, 34]]       week 1, shop 1

Constraints
-----------
Do not loop. Do not change `takings`.

Aim for
-------
One operation per step, with the shape written beside it.
"""

from __future__ import annotations

import torch


def week_rows(takings: torch.Tensor) -> torch.Tensor:
    shops, days = takings.shape
    weeks = days // 7
    # 1. split: the axis of the days becomes (week, weekday)
    split = takings.view(shops, weeks, 7)  # (shop, week, weekday)
    # 2. move: put the axes in the order in which they should vary, the slowest first
    # TODO: your code here
    raise NotImplementedError
    # 3. merge the two axes that number the rows, and return the result
    # TODO: your code here
    raise NotImplementedError
