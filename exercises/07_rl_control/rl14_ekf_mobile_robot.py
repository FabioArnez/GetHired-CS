"""rl14 · Extended Kalman Filter for a Mobile Robot  (hard · 40 min)

Skills: EKF localisation, analytic Jacobians, angle wrapping     Similar: Probabilistic Robotics ch. 7 (EKF localisation)
Why it matters: "filtering" is one of the topics of the robotics quiz reported for a Google DeepMind
robotics research-engineer loop (Glassdoor candidate report), and EKF localisation against known
landmarks is the canonical way to probe it; it is equally fair game for other
robotics roles. Interviewers check that you can derive the
Jacobians, use them in the right place, and handle angles (the classic bug that makes a real robot
spin when a landmark crosses +-180 deg behind it). Builds on rl09 (linear Kalman filter).

Problem
-------
State s = (x, y, theta): position in metres and heading in radians (0 = facing +x, counter-clockwise
positive). Control u = (v, w): forward speed (m/s) and turn rate (rad/s), held for dt seconds.
Landmarks are known points, an array of shape (K, 2), K >= 1. Every angle you return (theta,
bearings, wrapped innovations) lies in [-pi, pi]. NumPy only.

1. `wrap_angle(a)`: a wrapped to [-pi, pi]; works on floats and, element-wise, on arrays.

2. `motion_model(s, u, dt) -> (3,)`: one Euler step using the heading at the START of the step,
       x' = x + v dt cos(theta),   y' = y + v dt sin(theta),   theta' = wrap(theta + w dt).
   `motion_jacobian(s, u, dt) -> F (3, 3)`: F = d s' / d s, evaluated at (s, u).

3. `measurement_model(s, landmarks) -> (K, 2)`: row k is the (range, bearing) of landmark k,
       (dx, dy) = landmark_k - (x, y),   range = sqrt(dx^2 + dy^2),
       bearing = wrap(atan2(dy, dx) - theta)          (angle of the landmark in the robot's frame).
   `measurement_jacobian(s, landmarks) -> H (2K, 3)`: the Jacobian of the FLATTENED measurement
   vector [range_0, bearing_0, range_1, bearing_1, ...] = measurement_model(s, landmarks).ravel()
   with respect to s.

4. `EKF(x0, P0, Q, R, landmarks)`. Attributes: `x` (3,) and `P` (3, 3), the Gaussian belief N(x, P)
   (store COPIES of x0 and P0); `Q` (3, 3), process noise added at every predict; `R` (2, 2), the
   noise covariance of ONE (range, bearing) measurement (the same for every landmark; different
   landmarks are independent); `landmarks` (K, 2); `y` and `S`, the innovation and its covariance
   from the last update (None before the first update). Read the attributes at every call so a
   caller can change them between steps.
   - `predict(u, dt) -> x`:  F = motion_jacobian at the CURRENT estimate (before moving it), then
         x <- motion_model(x, u, dt),   P <- F P F^T + Q
   - `update(z) -> x`, with z (K, 2) the measured (range, bearing) of every landmark. Do ONE batch
     update of all K landmarks, linearised at the current (predicted) x:
         y = z.ravel() - measurement_model(x, landmarks).ravel(),  then wrap every bearing entry of y
         H = measurement_jacobian(x, landmarks),   R_all = block-diag(R, R, ..., R)   (2K, 2K)
         S = H P H^T + R_all,   K = P H^T S^-1   (use np.linalg.solve, not inv)
         x <- x + K y, then wrap theta
         P <- (I - K H) P (I - K H)^T + K R_all K^T      (Joseph form, as in rl09)
     Store y and S in `self.y`, `self.S`.

Examples
--------
    wrap_angle(3 * pi / 2)                              ->  -pi / 2
    motion_model([1, 2, pi / 2], [2.0, 0.5], dt=0.1)    ->  [1.0, 2.2, pi / 2 + 0.05]
    motion_model([0, 0, 3.1], [0.0, 1.0], dt=0.1)       ->  [0.0, 0.0, 3.2 - 2 pi] = [0, 0, -3.0832]
    motion_jacobian([0, 0, 0], [1.0, 0.0], dt=0.5)      ->  [[1, 0, 0], [0, 1, 0.5], [0, 0, 1]]
    measurement_model([0, 0, pi / 2], [[3.0, 4.0]])     ->  [[5.0, atan2(4, 3) - pi / 2]] = [[5.0, -0.6435]]
    measurement_model([0, 0, 3.0], [[-5.0, -0.5]])     ->  [[5.0249, 0.2413]]   (not -6.0419: wrapped)

Shapes
------
    s, x (3,)   u (2,)   landmarks, z (K, 2)   P, Q, F (3, 3)   R (2, 2)   H (2K, 3)   y (2K,)   S (2K, 2K)

Aim for
-------
Closed-form Jacobians, vectorised over landmarks (no Python loop over K). Say out loud where each
Jacobian is evaluated and why every angle difference is wrapped. Cost per update is O(K^3) for the
solve with S; fine for a handful of landmarks.
"""

from __future__ import annotations

import numpy as np


def wrap_angle(a: float | np.ndarray) -> float | np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def motion_model(s, u, dt: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def motion_jacobian(s, u, dt: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def measurement_model(s, landmarks) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def measurement_jacobian(s, landmarks) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


class EKF:
    def __init__(self, x0, P0, Q, R, landmarks):
        # TODO: self.x, self.P = float COPIES of x0, P0; store Q, R and landmarks (K, 2) as float arrays;
        # self.y = self.S = None (set by update: last innovation and its covariance)
        raise NotImplementedError

    def predict(self, u, dt: float) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError

    def update(self, z) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError
