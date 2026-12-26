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

# >>> HIDE
HINTS = [
    "Name the steps: centered = raw - offset, error = gain * centered - target, root = sqrt(error ** 2 + 1). `gain` needs "
    "a second axis to multiply the rows.",
    "The derivative of sqrt(u) is 1 / (2 * sqrt(u)) and that of error ** 2 is 2 * error, so one cell of root moves by "
    "error / root. The mean divides by the number of ALL cells, n * d.",
    "With g = (error / root) / error.size of shape (n, d): gain[i] was used along row i, each time multiplied by "
    "centered[i, j]. Multiply, then sum over axis 1.",
    "offset[j] was used along column j. It enters with a minus sign and is then multiplied by gain[i]: "
    "-(g * gain[:, None]).sum(axis=0).",
]
# <<< HIDE


def calibration_gradients(
    raw: np.ndarray, target: np.ndarray, gain: np.ndarray, offset: np.ndarray
) -> tuple[float, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    # forward, one name per step
    centered = raw - offset  # (n, d): offset was stretched over the rows
    error = gain[:, None] * centered - target  # (n, d): gain was stretched over the columns
    root = np.sqrt(error**2 + 1)  # (n, d)
    loss = float(root.mean())
    # backward
    g_error = error / root / error.size  # (n, d): the mean gives 1 / (n * d), the root gives error / root
    g_gain = (g_error * centered).sum(axis=1)  # (n,): gain[i] was used in every column of row i
    g_centered = g_error * gain[:, None]  # (n, d)
    g_offset = -g_centered.sum(axis=0)  # (d,): offset[j] was used in every row, with a minus sign
    return loss, g_gain, g_offset
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * d) time and memory, forward and backward alike.
# Two numbers were stretched in two directions: gain over the columns, offset over the rows. Each gradient is summed
#   over the direction in which its owner was stretched, which is also the only way to get the right shape, unless
#   n equals d. Test with n different from d.
# error / root always lies between -1 and 1: one wild reading can pull on the gain and the offset only so hard. With a
#   squared error the pull grows with the error. That is why losses of this kind are used when some targets are wrong.
# Common mistakes: a mean instead of a sum over the stretched axis (the 1 / (n * d) is already in g_error), dividing by
#   n only, and losing the minus sign of the offset. Measuring one coordinate of each gradient finds all three.
# <<< HIDE
