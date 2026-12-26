"""rl11 · Rotations: Quaternions, Rotation Matrices, Homogeneous Transforms  (medium · 30 min)

Skills: SO(3)/SE(3) bookkeeping, robust conversions, frame conventions     Similar: Sola, quaternion kinematics
Why it matters: every drone, arm and mobile base juggles frames (world, body, camera, end effector).
Frame and convention mistakes (w-first vs w-last, active vs passive, R vs R^T) are the most common
robotics bugs, and interviewers probe them with exactly these conversions. The matrix -> quaternion
branch selection is the classic "does it break near 180 degrees?" follow-up.

Problem
-------
Conventions: quaternions are NumPy arrays q = (w, x, y, z) (scalar first), Hamilton product, and
represent the rotation of a vector v as q (0, v) q*. Rotation matrices act on column vectors
(v' = R v). Inputs need not be unit: normalise quaternions and axes where needed. NumPy only.

1. `quat_to_matrix(q) -> (3, 3)` rotation matrix of the (normalised) quaternion.
2. `matrix_to_quat(R) -> (4,)` unit quaternion with quat_to_matrix(q) == R. q and -q are the same
   rotation: either is accepted. Must be accurate for ALL rotations, including angles near 180 deg
   (where w ~ 0): choose the numerically largest of w, x, y, z to divide by (Shepperd's method).
3. `quat_multiply(q1, q2) -> (4,)` Hamilton product q1 * q2, so that
   quat_to_matrix(q1 * q2) = quat_to_matrix(q1) @ quat_to_matrix(q2)  (apply q2 first, then q1).
4. `quat_rotate(q, v) -> v'` rotates v of shape (3,) or (N, 3) (row vectors) by q.
5. `axis_angle_to_matrix(axis, angle) -> (3, 3)` via Rodrigues' formula
       R = I + sin(theta) [k]_x + (1 - cos(theta)) [k]_x^2,    k = axis / |axis|,
   with [k]_x the skew-symmetric cross-product matrix; right-hand rule (positive = counter-clockwise).
6. Homogeneous transforms T = [[R, t], [0, 0, 0, 1]] (4, 4):
   `make_transform(R, t)`, `invert_transform(T)` (use R^T, not a general 4x4 inverse), and
   `transform_points(T, p)` for p of shape (N, 3) -> (N, 3). Composition is T1 @ T2 (apply T2 first).

Examples
--------
    q_z90 = (cos 45deg, 0, 0, sin 45deg):  quat_to_matrix(q_z90) = [[0,-1,0],[1,0,0],[0,0,1]]
    quat_rotate(q_z90, [1, 0, 0])            -> [0, 1, 0]      (x-axis to y-axis)
    axis_angle_to_matrix([1, 0, 0], pi / 2)  -> [[1,0,0],[0,0,-1],[0,1,0]]   (y to z)
    matrix_to_quat(diag(1, -1, -1))          -> (0, 1, 0, 0) or its negative  (180 deg about x: w = 0)

Shapes
------
    q (4,)   R (3, 3)   T (4, 4)   v (3,) or (N, 3)   p (N, 3)

Aim for
-------
Closed-form expressions, no loops over points, no np.linalg.inv for rigid transforms.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "quat_to_matrix for unit (w, x, y, z): first row [1 - 2(y^2 + z^2), 2(xy - wz), 2(xz + wy)]; the rest "
    "follows by symmetry (off-diagonals: xy +- wz, xz -+ wy, yz +- wx). Check it on the z-90 example.",
    "matrix_to_quat: for a unit quaternion 4w^2 = 1 + tr(R), 4x^2 = 1 + R00 - R11 - R22, "
    "4y^2 = 1 - R00 + R11 - R22, 4z^2 = 1 - R00 - R11 + R22. Take the LARGEST of the four, compute it "
    "with a square root, and get the other three from off-diagonal sums/differences divided by it "
    "(e.g. 4wx = R21 - R12, 4xy = R01 + R10).",
    "Hamilton product: w = w1 w2 - v1.v2, v = w1 v2 + w2 v1 + v1 x v2. Rotating row vectors: "
    "v' = v @ R.T. Rigid inverse: [[R^T, -R^T t], [0, 1]].",
]
# <<< HIDE


def quat_to_matrix(q) -> np.ndarray:
    # >>> SOLUTION
    w, x, y, z = np.asarray(q, dtype=float) / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )
    # <<< SOLUTION


def matrix_to_quat(R) -> np.ndarray:
    # >>> SOLUTION
    R = np.asarray(R, dtype=float)
    tr = np.trace(R)
    # 4 w^2 = 1 + tr, 4 x^2 = 1 + R00 - R11 - R22, ... : divide by the largest to avoid 0 / 0
    cands = [tr, R[0, 0], R[1, 1], R[2, 2]]
    i = int(np.argmax(cands))
    if i == 0:
        s = 2.0 * np.sqrt(1.0 + tr)  # s = 4 w
        q = [0.25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    elif i == 1:
        s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])  # s = 4 x
        q = [(R[2, 1] - R[1, 2]) / s, 0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s]
    elif i == 2:
        s = 2.0 * np.sqrt(1.0 - R[0, 0] + R[1, 1] - R[2, 2])  # s = 4 y
        q = [(R[0, 2] - R[2, 0]) / s, (R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s]
    else:
        s = 2.0 * np.sqrt(1.0 - R[0, 0] - R[1, 1] + R[2, 2])  # s = 4 z
        q = [(R[1, 0] - R[0, 1]) / s, (R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    q /= np.linalg.norm(q)
    return q if q[0] >= 0 else -q  # canonical sign (optional): w >= 0
    # <<< SOLUTION


def quat_multiply(q1, q2) -> np.ndarray:
    # >>> SOLUTION
    w1, v1 = q1[0], np.asarray(q1[1:], dtype=float)
    w2, v2 = q2[0], np.asarray(q2[1:], dtype=float)
    w = w1 * w2 - v1 @ v2
    v = w1 * v2 + w2 * v1 + np.cross(v1, v2)  # the cross product makes it non-commutative
    return np.concatenate([[w], v])
    # <<< SOLUTION


def quat_rotate(q, v) -> np.ndarray:
    # >>> SOLUTION
    q = np.asarray(q, dtype=float) / np.linalg.norm(q)
    w, u = q[0], q[1:]
    v = np.asarray(v, dtype=float)
    # q (0, v) q* expanded: v + 2 w (u x v) + 2 u x (u x v); works row-wise for (N, 3)
    uv = np.cross(u, v)
    return v + 2.0 * w * uv + 2.0 * np.cross(u, uv)
    # <<< SOLUTION


def axis_angle_to_matrix(axis, angle: float) -> np.ndarray:
    # >>> SOLUTION
    k = np.asarray(axis, dtype=float)
    k = k / np.linalg.norm(k)
    Kx = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])  # Kx @ v = k x v
    return np.eye(3) + np.sin(angle) * Kx + (1.0 - np.cos(angle)) * (Kx @ Kx)
    # <<< SOLUTION


def make_transform(R, t) -> np.ndarray:
    # >>> SOLUTION
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T
    # <<< SOLUTION


def invert_transform(T) -> np.ndarray:
    # >>> SOLUTION
    R, t = T[:3, :3], T[:3, 3]
    # x = R y + t  =>  y = R^T x - R^T t
    return make_transform(R.T, -R.T @ t)
    # <<< SOLUTION


def transform_points(T, p) -> np.ndarray:
    # >>> SOLUTION
    p = np.asarray(p, dtype=float)
    return p @ T[:3, :3].T + T[:3, 3]  # row vectors: (R p^T)^T = p R^T
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Conventions to state out loud: scalar-first (w, x, y, z) here, Eigen and ROS messages use
#   (x, y, z, w) in storage; SciPy's Rotation.from_quat is scalar-LAST by default. Hamilton (this) vs
#   JPL quaternions (different multiplication order, used in some VIO papers). Active (rotate the
#   vector) vs passive (change the frame) rotations differ by a transpose. A transform named
#   T_world_body maps body coordinates to world: p_world = T_world_body @ p_body, and
#   T_a_c = T_a_b @ T_b_c (the inner indices cancel).
# * Double cover: q and -q give the same R. When interpolating (slerp) or averaging, flip one of them
#   so that q1 . q2 >= 0, otherwise you take the long way round.
# * Why Shepperd's branch: the textbook w = sqrt(1 + tr) / 2 and x = (R21 - R12) / (4 w) divides by
#   w -> 0 near 180 degrees; picking the largest of the four squared components keeps the divisor
#   >= 1/2 in magnitude, so the result is accurate everywhere.
# * Why quaternions in state estimators and learning: 4 numbers, no gimbal lock (unlike Euler angles),
#   cheap to renormalise (vs re-orthonormalising a matrix with SVD). For neural-network outputs, the
#   6-D representation (two columns + Gram-Schmidt, Zhou et al. 2019) is continuous and trains better
#   than quaternions or Euler angles.
# * Rodrigues = the exponential map exp([theta k]_x) from so(3) to SO(3) (the tests compare with a
#   matrix-exponential series); its inverse (log map) gives the axis-angle error used in attitude
#   controllers such as PX4's and Lee's geometric SE(3) controller.
# * Pitfalls: forgetting to normalise; q (0, v) q^{-1} with the conjugate of the wrong quaternion;
#   using np.linalg.inv on a 4x4 transform (slower, and not exactly rigid after rounding);
#   multiplying transforms in the wrong order; mixing degrees and radians.
# * Follow-ups: Euler angles and gimbal lock (pitch = +-90 deg); slerp; angular velocity
#   q_dot = 0.5 q * (0, omega_body); error-state Kalman filters keep a 3-D rotation error.
# <<< HIDE
