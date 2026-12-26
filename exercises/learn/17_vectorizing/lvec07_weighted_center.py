"""lvec07 · Which Way to Move a Center  (easy · 10 min)

Lesson: A gradient by hand, and how to check it (learn/17_vectorizing)
Kind: complete the missing lines.

Problem
-------
`points` has shape (n, d), `weights` has shape (n,) and `center` has shape (d,). The loss is the weighted sum of the
squared distances from the points to the center:

    loss = sum over i of  weights[i] * (sum over j of  (center[j] - points[i, j]) ** 2)

Return the loss as a float, and its gradient with respect to `center`. The forward pass is given; go backward
through it.

Examples
--------
    points = [[0, 0], [2, 4], [4, 2]],  weights = [1, 2, 1],  center = [1, 1]
    ->  loss 32.0,  gradient [-8, -12]

Shapes
------
points (n, d), weights (n,), center (d,)  ->  a float, and an array of shape (d,)

Aim for
-------
No Python loop. Say the shape of each gradient before you write its line.
"""

from __future__ import annotations

import numpy as np


def center_loss(points: np.ndarray, weights: np.ndarray, center: np.ndarray) -> tuple[float, np.ndarray]:
    # forward
    diff = center - points  # (n, d): center was stretched over the n rows
    distances = (diff**2).sum(axis=1)  # (n,)
    loss = float((weights * distances).sum())
    # 1. backward: the gradient of the loss with respect to every cell of `diff`, shape (n, d)
    # TODO: your code here
    raise NotImplementedError
    # 2. from `diff` back to `center`, shape (d,)
    # TODO: your code here
    raise NotImplementedError
    return loss, g_center
