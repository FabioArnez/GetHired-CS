"""lvec05 · Average Factor per Day  (easy · 8 min)

Lesson: Numbers too large, too small, too close (learn/17_vectorizing)
Kind: complete the missing lines.

Problem
-------
Several quantities (cultures of bacteria, bank accounts, signals in a cable) were followed over the same k periods.
`factors` has shape (n, k): during period j, quantity i was multiplied by `factors[i, j]`. `days` has shape (k,):
period j lasted `days[j]` days.

The average factor per day of quantity i is the one number that, applied once on every day, gives the same final
result. That is the product of row i, to the power 1 / (number of days in all). Return these averages, shape (n,).

The product of a row may be far too large or far too small for a float, although the average is an ordinary number.

Examples
--------
    average_daily_factor([[4, 2], [1, 1]], [2, 1])        ->  [2, 1]        (4 * 2 = 8 over 3 days: 2 per day)
    average_daily_factor([[0.01, 0.01, 0.01]], [1, 1, 1]) ->  [0.01]
    average_daily_factor(np.full((1, 500), 0.001), np.ones(500))  ->  [0.001]   (the product is 1e-1500)

Shapes
------
factors (n, k) with every factor above 0,  days (k,) with every length above 0  ->  (n,)

Aim for
-------
No Python loop, and no intermediate result that can overflow or underflow. O(n * k) time.
"""

from __future__ import annotations

import numpy as np


def average_daily_factor(factors: np.ndarray, days: np.ndarray) -> np.ndarray:
    factors = np.asarray(factors, dtype=np.float64)  # (n, k)
    total_days = np.asarray(days, dtype=np.float64).sum()  # one number
    # 1. the log of every row's product, without ever forming the product: shape (n,)
    # TODO: your code here
    raise NotImplementedError
    # 2. take the root while still in logs, then leave the logs and return the result: shape (n,)
    # TODO: your code here
    raise NotImplementedError
