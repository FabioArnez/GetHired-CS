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


def minutes_between(departures: np.ndarray, arrivals: np.ndarray) -> np.ndarray:
    # 1. give each array an axis of its own: departures as a column, arrivals as a row; call them `start` and `end`
    # TODO: your code here
    raise NotImplementedError
    # 2. every arrival minus every departure, shape (n, m); call it `minutes`
    # TODO: your code here
    raise NotImplementedError
    # 3. a negative number means "on the next day": the remainder modulo one day adds 1440 to it
    return minutes % (24 * 60)
