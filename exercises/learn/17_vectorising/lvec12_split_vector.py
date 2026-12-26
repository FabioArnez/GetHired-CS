"""lvec12 · What the Known Directions Explain  (easy · 15 min)

Lesson: Solve, factor, project (learn/17_vectorising)
Kind: write it yourself.

Problem
-------
`v` is a vector with n numbers. Each row of `directions` is a direction in the same space. The directions are
perpendicular to each other (the dot product of two different rows is 0), but they may have any length above 0.

Split `v` into two vectors, `part` and `rest`:

  * part + rest = v;
  * `part` is a mixture of the directions;
  * `rest` is perpendicular to every direction.

Return the pair (part, rest). `v` must not be changed.

Examples
--------
    split(np.array([6.0, 3.0, 3.0]), np.array([[1.0, 2.0, 2.0], [2.0, -2.0, 1.0]]))
        ->  part = [4, 2, 5], rest = [2, 1, -2]        (2 times the first direction plus 1 time the second)
    split(np.array([3.0, 4.0]), np.array([[2.0, 0.0]]))
        ->  part = [3, 0], rest = [0, 4]

Shapes
------
`v` has shape (n,), `directions` has shape (k, n) with 0 <= k <= n; both results have shape (n,). With k = 0 nothing is
explained: `part` is all zeros.

Aim for
-------
O(k * n) time, no Python loop, no solver (np.linalg is not needed).
"""

from __future__ import annotations

import numpy as np


def split(v: np.ndarray, directions: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
