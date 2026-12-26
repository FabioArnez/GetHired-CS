"""rl16 · Pinhole Cameras: Projection and Triangulation  (medium · 30 min)

Skills: homogeneous coordinates, K [R|t], DLT via SVD, batched linear algebra     Similar: multiple-view geometry
Why it matters: camera geometry is the bridge between pixels and meters in robotics and
world-model work (UAV navigation, wrist cameras, 3D-aware encoders). It is a plausible
follow-up in robotics research-engineer loops, and DLT
triangulation is a compact test of "can you turn geometry into a null-space problem".

Problem
-------
A camera has intrinsics K (3, 3) and extrinsics (R, t): R (3, 3) is a rotation and t (3,)
a translation such that a world point X (3,) has camera-frame coordinates  Xc = R @ X + t.
The camera looks along +z, so a point is in front of it when Xc[2] > 0. The pixel is
    [u, v, 1] ~ K @ Xc          (equal up to the scale factor Xc[2], the depth).

Implement, with `N` points stacked in rows:

    project(K, R, t, X)             X (N, 3) -> (uv (N, 2), in_front (N,) bool)
        in_front[i] is True iff the depth of point i is > 0. Do not raise for points behind
        the camera; still return their (meaningless) pixels.
    backproject(K, R, t, uv, depth) uv (N, 2), depth (N,) -> X (N, 3) world points
        `depth` is the camera-frame z of each point (not the distance along the ray).
        This inverts `project` for points with that depth.
    triangulate(P1, P2, uv1, uv2)   P1, P2 (3, 4) projection matrices K [R|t];
        uv1, uv2 (N, 2) pixels of the same N points in the two views -> X (N, 3).
        Use the linear DLT: for each point and view, u * P[2] - P[0] and v * P[2] - P[1]
        (P[i] = row i) must annihilate the homogeneous point; stack the four rows and take
        the right singular vector of the smallest singular value. No Python loop over
        points is needed (np.linalg.svd is batched).
    reprojection_error(P, X, uv)    P (3, 4), X (N, 3), uv (N, 2) -> (N,) Euclidean pixel
        distance between project(X) and the observed uv.

Examples
--------
    K = [[500, 0, 320], [0, 500, 240], [0, 0, 1]],  R = I,  t = 0
    project(K, R, t, [[0, 0, 2], [1, 0, 2], [0, 0, -1]])
        -> uv = [[320, 240], [570, 240], [320, 240]],  in_front = [True, True, False]
    backproject(K, R, t, [[570, 240]], [2.0])  ->  [[1, 0, 2]]

Shapes
------
Inputs are float64 arrays; outputs are float64 (bool for the mask).

Aim for
-------
Fully vectorized (batched einsum / matmul, batched SVD). Say out loud: intrinsics map
camera frame to pixels, extrinsics map world to camera frame, and P = K [R|t].
"""

from __future__ import annotations

import numpy as np


def projection_matrix(K: np.ndarray, R: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Given helper: the (3, 4) matrix P = K [R | t]."""
    return K @ np.hstack([R, np.asarray(t, dtype=float).reshape(3, 1)])


def project(K: np.ndarray, R: np.ndarray, t: np.ndarray, X: np.ndarray):
    # TODO: your code here
    raise NotImplementedError


def backproject(K: np.ndarray, R: np.ndarray, t: np.ndarray, uv: np.ndarray, depth: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def triangulate(P1: np.ndarray, P2: np.ndarray, uv1: np.ndarray, uv2: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def reprojection_error(P: np.ndarray, X: np.ndarray, uv: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
