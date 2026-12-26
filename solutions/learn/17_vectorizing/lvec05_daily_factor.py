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

# >>> HIDE
HINTS = [
    "What is the log of a product? And what does a power, x ** (1 / total), become in logs?",
    "Step 1: `np.log(factors)` has shape (n, k). Add up each row, which removes axis 1.",
    "Step 2: divide the log of the product by `total_days`, then undo the log with `np.exp`.",
]
# <<< HIDE


def average_daily_factor(factors: np.ndarray, days: np.ndarray) -> np.ndarray:
    factors = np.asarray(factors, dtype=np.float64)  # (n, k)
    total_days = np.asarray(days, dtype=np.float64).sum()  # one number
    # 1. the log of every row's product, without ever forming the product: shape (n,)
    # >>> SOLUTION
    log_product = np.log(factors).sum(axis=1)
    # <<< SOLUTION
    # 2. take the root while still in logs, then leave the logs and return the result: shape (n,)
    # >>> SOLUTION
    return np.exp(log_product / total_days)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * k) time, O(n * k) memory for the logs.
# With days all equal to 1 this is the geometric mean: exp of the mean of the logs. The twist here is what the sum of
#   the logs is divided by: the number of days, not the number of periods.
# Leaving the logs at the end is safe only because the average is an ordinary number. If the product itself were asked
#   for, there would be no float to hold it, and the right answer would be its log.
# factors.prod(axis=1) ** (1 / total_days) is correct on paper. With 500 factors of 0.001 the product is stored as 0
#   and so is its root; with 500 factors of 1000 both are inf.
# The perplexity of a language model is built in the same way: the exp of an average of negative log-probabilities.
# <<< HIDE
