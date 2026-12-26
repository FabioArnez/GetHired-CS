"""lvec10 · A Median With Its Standard Error  (easy · 15 min)

Lesson: Random numbers you can reason about (learn/17_vectorizing)
Kind: write it yourself.

Problem
-------
`values` holds n measurements. You report their median, and you want to say how far off it probably is. For a median
there is no short formula like the one for an average, so the experiment is imitated many times: each imitation takes n
of the measurements at random (the same one may be taken several times) and computes the median of what it took. The
standard error of the median is the sample standard deviation (divide by the number of imitations minus 1) of the
medians of the imitations.

The random part has been done for you. Row r of `positions` holds the n positions in `values` that imitation r took.

Return a pair of Python floats: the median of `values` itself, and its standard error.

Examples
--------
    values = np.array([4.0, 8.0, 20.0])
    positions = np.array([[0, 0, 1], [0, 2, 0], [1, 0, 0], [2, 1, 0]])
    median_with_error(values, positions)   ->  (8.0, 2.0)

    The four imitations measured [4, 4, 8], [4, 20, 4], [8, 4, 4] and [20, 8, 4]. Their medians are 4, 4, 4 and 8.

Shapes
------
`values` has shape (n,), `positions` has shape (repeats, n) and holds whole numbers from 0 to n - 1.
repeats is at least 2. n may be even: the median is then the mean of the two middle values, as np.median computes it.

Aim for
-------
No Python loop over the imitations.
"""

from __future__ import annotations

import numpy as np


def median_with_error(values: np.ndarray, positions: np.ndarray) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError
