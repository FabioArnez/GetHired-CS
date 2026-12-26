"""larr10 · Measure from the Group's Own Mean  (easy · 12 min)

Lesson: Sums and means per group (learn/16_arrays)
Kind: write it yourself.

Problem
-------
`values[i]` is a measurement and `labels[i]` the group it belongs to. Return a float array of the same length: every
value minus the mean of the values of its own group.

The groups are numbered with whole numbers from 0, but some numbers may not occur at all, and the number of groups is
not given. The inputs must not change, and no NumPy warning may appear.

Examples
--------
    center_by_group([1, 5, 3, 10], [0, 0, 0, 2])   ->  [-2., 2., 0., 0.]     (means 3 and 10; group 1 is empty)
    center_by_group([4, 7], [1, 0])                ->  [0., 0.]
    center_by_group([1, 2], [3, 3])                ->  [-0.5, 0.5]

Shapes
------
    values (n,) int or float;  labels (n,) int, at least 0;  n is at least 1

Aim for
-------
No Python loop, neither over the values nor over the groups: O(n + largest label) time.
"""

from __future__ import annotations

import numpy as np


def center_by_group(values: np.ndarray, labels: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
