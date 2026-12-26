"""lvec10 · A Median With Its Standard Error  (easy · 15 min)

Lesson: Random numbers you can reason about (learn/17_vectorising)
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

# >>> HIDE
HINTS = [
    "Indexing with an array of positions gives a result with the shape of the positions. What is the shape of "
    "`values[positions]`?",
    "`values[positions]` has shape (repeats, n): one imitation per row. You need one median per row.",
    "`np.median(x, axis=1)` gives shape (repeats,). The standard error is the scatter of these numbers.",
    "`np.std` divides by the number of values; with `ddof=1` it divides by one less. Do not divide by a root "
    "afterwards: the scatter of the medians is already the error of one median.",
]
# <<< HIDE


def median_with_error(values: np.ndarray, positions: np.ndarray) -> tuple[float, float]:
    # >>> SOLUTION
    imitations = values[positions]  # (repeats, n): what every imitation measured
    medians = np.median(imitations, axis=1)  # (repeats,): one estimate per imitation
    return float(np.median(values)), float(medians.std(ddof=1))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(repeats * n) time and memory (np.median selects the middle, it does not need a full sort).
# The twist: no division by a root. s / sqrt(n) turns the scatter of single VALUES into the error of an average. Here
#   the numbers whose scatter is measured are already estimates, each made from n values. Dividing by sqrt(repeats)
#   as well would claim that more imitations make the measurements better. They do not: more imitations only make
#   the standard error itself steadier.
# The estimate you report is the median of the real measurements, not the average of the imitated medians.
# In practice: positions = rng.integers(0, n, size=(repeats, n)) with a few hundred repeats or more.
# The same three lines work for any estimate: change the function that is applied along axis 1.
# <<< HIDE
