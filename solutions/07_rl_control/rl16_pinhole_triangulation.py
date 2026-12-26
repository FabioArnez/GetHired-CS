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


# >>> HIDE
HINTS = [
    "Work in homogeneous coordinates: Xc = X @ R.T + t for all rows at once; then x = Xc @ K.T "
    "gives [u*z, v*z, z]. What do you divide by?",
    "backproject: the ray is z * K^-1 [u, v, 1] in the camera frame; then invert Xc = R X + t, "
    "using R^-1 = R^T.",
    "triangulate: a homogeneous X_h = [X, 1] satisfies u * (P[2] @ X_h) - P[0] @ X_h = 0 and the same for v. "
    "Four rows per point form A (N, 4, 4) with A @ X_h = 0.",
    "X_h is the right singular vector for the smallest singular value: np.linalg.svd(A)[2][:, -1]. "
    "Divide by its last entry (homogeneous scale).",
]
# <<< HIDE


def project(K: np.ndarray, R: np.ndarray, t: np.ndarray, X: np.ndarray):
    # >>> SOLUTION
    Xc = X @ R.T + t                      # world -> camera frame
    x = Xc @ K.T                          # homogeneous pixels, scaled by depth
    depth = x[:, 2]
    safe = np.where(depth == 0, 1.0, depth)  # avoid 0/0 for points in the camera plane
    uv = x[:, :2] / safe[:, None]
    return uv, depth > 0
    # <<< SOLUTION


def backproject(K: np.ndarray, R: np.ndarray, t: np.ndarray, uv: np.ndarray, depth: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    uv1 = np.hstack([uv, np.ones((len(uv), 1))])
    Xc = (uv1 @ np.linalg.inv(K).T) * depth[:, None]   # point on the ray at z = depth
    return (Xc - t) @ R                                # R^-1 (Xc - t) = R^T (Xc - t), row-wise
    # <<< SOLUTION


def triangulate(P1: np.ndarray, P2: np.ndarray, uv1: np.ndarray, uv2: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    rows = []
    for P, uv in ((P1, uv1), (P2, uv2)):
        rows.append(uv[:, 0:1] * P[2] - P[0])   # (N, 4)
        rows.append(uv[:, 1:2] * P[2] - P[1])
    A = np.stack(rows, axis=1)                  # (N, 4, 4)
    Xh = np.linalg.svd(A)[2][:, -1]             # null-space direction, (N, 4)
    return Xh[:, :3] / Xh[:, 3:4]
    # <<< SOLUTION


def reprojection_error(P: np.ndarray, X: np.ndarray, uv: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    Xh = np.hstack([X, np.ones((len(X), 1))])
    x = Xh @ P.T
    pred = x[:, :2] / x[:, 2:3]
    return np.linalg.norm(pred - uv, axis=1)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Intrinsics K (focal lengths, principal point, skew) are properties of the camera and lens;
#   extrinsics (R, t) are the camera pose (t = -R @ camera_center). Lens distortion is applied
#   before K in real pipelines (undistort first, then this model).
# * Homogeneous coordinates turn the perspective division into a linear map: x ~ P X_h.
#   "~" means up to scale, which is why triangulation is a null-space problem, not a solve.
# * DLT is algebraic, not geometric: it minimizes ||A X_h|| (weighted by depth), not the pixel
#   error. Follow-ups: the "optimal" method minimizes reprojection error (Gauss-Newton refine
#   from the DLT start), and pixel coordinates should be normalized (Hartley) for stability
#   when using the 8-point algorithm; here float64 makes plain DLT fine.
# * Epipolar geometry in one paragraph: a pixel in view 1 constrains its match in view 2 to a
#   line (the epipolar line). In normalized coordinates x2^T E x1 = 0 with E = [t]_x R the
#   essential matrix (relative pose, 5 DoF); in pixels x2^T F x1 = 0 with F = K2^-T E K1^-1
#   (rank 2, 7 DoF). Estimating E/F from matches (8-point + RANSAC) and decomposing E gives
#   R and t up to a positive scale, which you then triangulate with.
# * Scale ambiguity: with one camera (monocular drone), the translation from E has unit norm,
#   so reconstructions are correct only up to a global scale. You need an IMU, barometer,
#   known object size, stereo baseline or a learned depth prior to fix metric scale.
# * Pitfalls: mixing camera-to-world and world-to-camera conventions; using distance instead of
#   z as depth; forgetting the cheirality check (point must be in front of BOTH cameras;
#   in_front tells you); triangulating with near-zero baseline (depth error blows up).
# * Related: rl11_rotations_transforms (R, t composition), rl14_ekf_mobile_robot.
# <<< HIDE
