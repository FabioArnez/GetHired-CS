"""larr05 · Every Departure, Every Arrival  (easy · 8 min)

Lesson: Shapes that stretch: broadcasting (learn/16_arrays)
Kind: complete the missing lines.

Problem
-------
Times are whole minutes since midnight, from 0 to 1439. `departures` has shape (n,) and `arrivals` has shape (m,).
Return an array of shape (n, m) that holds, for every departure i and every arrival j, the minutes from departure i to
arrival j.

An arrival whose time of day is earlier than the departure belongs to the next day: from 23:50 (1430) to 00:10 (10)
it is 20 minutes. No journey takes a whole day or longer, so equal times are 0 minutes apart.

Examples
--------
    minutes_between([600, 1430], [630, 10, 1435])   ->  [[30, 850, 835], [640, 20, 5]]

Constraints
-----------
n and m may be different, and both are at least 1.

Aim for
-------
No Python loop; O(n * m) time and memory, the size of the result.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Rows are departures and columns are arrivals. So the departures must stand on axis 0, the arrivals on axis 1.",
    "`None` in an index makes an axis of length 1: departures[:, None] has shape (n, 1).",
    "The arrivals need shape (1, m): arrivals[None, :].",
    "Minutes from i to j: arrival minus departure. The negative ones are repaired by step 3, which is given.",
]
# <<< HIDE


def minutes_between(departures: np.ndarray, arrivals: np.ndarray) -> np.ndarray:
    # 1. give each array an axis of its own: departures as a column, arrivals as a row; call them `start` and `end`
    # >>> SOLUTION
    start = departures[:, None]  # (n, 1)
    end = arrivals[None, :]  # (1, m)
    # <<< SOLUTION
    # 2. every arrival minus every departure, shape (n, m); call it `minutes`
    # >>> SOLUTION
    minutes = end - start  # (1, m) - (n, 1) -> (n, m)
    # <<< SOLUTION
    # 3. a negative number means "on the next day": the remainder modulo one day adds 1440 to it
    return minutes % (24 * 60)


# >>> HIDE
# Notes
# -----
# Complexity: O(n * m) time and memory. Both stretched inputs are views; only the result is new.
# The order of the subtraction does not decide the shape: (1, m) - (n, 1) and (n, 1) - (1, m) both give (n, m). It is
#   the place of the None that says which array the rows belong to.
# With n == m, forgetting both None gives n numbers and no error: departure i is then paired with arrival i only.
# In Python and NumPy the remainder takes the sign of the divisor: -20 % 1440 is 1420. In C and Java it would be -20.
# <<< HIDE
