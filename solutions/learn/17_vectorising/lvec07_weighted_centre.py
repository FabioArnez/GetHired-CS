"""lvec07 · Which Way to Move a Centre  (easy · 10 min)

Lesson: A gradient by hand, and how to check it (learn/17_vectorising)
Kind: complete the missing lines.

Problem
-------
`points` has shape (n, d), `weights` has shape (n,) and `centre` has shape (d,). The loss is the weighted sum of the
squared distances from the points to the centre:

    loss = sum over i of  weights[i] * (sum over j of  (centre[j] - points[i, j]) ** 2)

Return the loss as a float, and its gradient with respect to `centre`. The forward pass is given; go backwards
through it.

Examples
--------
    points = [[0, 0], [2, 4], [4, 2]],  weights = [1, 2, 1],  centre = [1, 1]
    ->  loss 32.0,  gradient [-8, -12]

Shapes
------
points (n, d), weights (n,), centre (d,)  ->  a float, and an array of shape (d,)

Aim for
-------
No Python loop. Say the shape of each gradient before you write its line.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "A gradient has the shape of the thing it belongs to: g_diff is (n, d), g_centre is (d,).",
    "One cell of `diff` enters the loss as weights[i] * diff[i, j] ** 2. Its derivative is 2 * weights[i] * diff[i, j].",
    "`weights` is (n,) and `diff` is (n, d). To multiply every row by its own weight, make it a column: "
    "weights[:, None].",
    "centre[j] was used in every row, so its gradient is the sum of column j of g_diff.",
]
# <<< HIDE


def centre_loss(points: np.ndarray, weights: np.ndarray, centre: np.ndarray) -> tuple[float, np.ndarray]:
    # forward
    diff = centre - points  # (n, d): centre was stretched over the n rows
    distances = (diff**2).sum(axis=1)  # (n,)
    loss = float((weights * distances).sum())
    # 1. backward: the gradient of the loss with respect to every cell of `diff`, shape (n, d)
    # >>> SOLUTION
    g_diff = 2 * weights[:, None] * diff
    # <<< SOLUTION
    # 2. from `diff` back to `centre`, shape (d,)
    # >>> SOLUTION
    g_centre = g_diff.sum(axis=0)
    # <<< SOLUTION
    return loss, g_centre


# >>> HIDE
# Notes
# -----
# Complexity: O(n * d) time and memory, the same as the forward pass.
# diff = centre - points has the local derivative +1 for centre. Written as points - centre it would be -1, and the
#   sign would come back in step 2. A gradient with the wrong sign is the first thing a measurement finds.
# Where is the gradient zero? sum_i weights[i] * (centre - points[i]) = 0 gives centre = the weighted mean of the
#   points. So the best centre can be written down, and no descent is needed. Most losses are not that kind.
# There is no division by n: the loss is a sum. With a mean in the loss, the 1/n appears in step 1, and step 2 stays
#   a sum.
# <<< HIDE
