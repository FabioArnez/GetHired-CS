"""lvec08 · Gradients for a Row of Sensors  (medium · 18 min)

Lesson: A gradient by hand, and how to check it (learn/17_vectorizing)
Kind: write it yourself.

Problem
-------
n sensors measure d channels each. `raw[i, j]` is what sensor i reported on channel j, and `target[i, j]` is the true
value. A reading is corrected with one gain per sensor and one offset per channel:

    corrected[i, j] = gain[i] * (raw[i, j] - offset[j])
    error[i, j]     = corrected[i, j] - target[i, j]
    loss            = mean over all n * d cells of  sqrt(error[i, j] ** 2 + 1)

The loss behaves like the absolute value for large errors, without its corner at 0.

Return three things: the loss as a float, its gradient with respect to `gain`, and its gradient with respect to
`offset`. Derive them by hand; do not measure them with differences.

Examples
--------
    raw = [[2.5, 1, 3], [4.5, -1, 0.5]],  target = [[2.25, 0, 5.25], [7.25, -4.75, 1]]
    gain = [1.5, 2],  offset = [0.5, 1, 0]
        the errors are [[0.75, 0, -0.75], [0.75, 0.75, 0]]
    ->  loss 1.1667 (7 / 6),  gradient for gain [-0.1, 0.2],  gradient for offset [-0.35, -0.2, 0.15]

Shapes
------
raw, target (n, d), gain (n,), offset (d,)  ->  a float, an array (n,), an array (d,)

Aim for
-------
No Python loop. Write the forward pass with one name per step, then one backward line per step, with the shape of
every array as a comment.
"""

from __future__ import annotations

import numpy as np


def calibration_gradients(
    raw: np.ndarray, target: np.ndarray, gain: np.ndarray, offset: np.ndarray
) -> tuple[float, np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
