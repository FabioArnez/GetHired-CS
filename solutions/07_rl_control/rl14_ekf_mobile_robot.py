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

# >>> HIDE
HINTS = [
    "Differentiate one output at a time. Motion: only x' and y' depend on theta (d/dtheta of v dt cos(theta) is "
    "-v dt sin(theta)); the rest of F is the identity. Measurement: with dx = lx - x, note d(dx)/dx = -1, and "
    "the bearing depends on theta through '- theta'.",
    "With q = dx^2 + dy^2 and r = sqrt(q): range row = [-dx / r, -dy / r, 0]; since d atan2(dy, dx) = "
    "(dx d(dy) - dy d(dx)) / q, bearing row = [dy / q, -dx / q, -1]. Build an array of shape (K, 2, 3) (landmark, "
    "range/bearing, state) and reshape it to (2K, 3): that gives exactly the interleaved order of z.ravel().",
    "Angles: wrap_angle(a) = (a + pi) % (2 pi) - pi. Wrap theta after predict and after update, and wrap y[1::2] "
    "(the bearing innovations) before K @ y: otherwise a landmark almost straight behind the robot yields a "
    "2 pi 'error' and the estimate jumps. In predict, compute F BEFORE overwriting self.x.",
    "update: R_all = np.kron(np.eye(K), R) (block-diagonal, matching the interleaved order); "
    "K = np.linalg.solve(S, H @ P).T; A = I - K H; P = A P A^T + K R_all K^T, then symmetrise.",
]
# <<< HIDE


def wrap_angle(a: float | np.ndarray) -> float | np.ndarray:
    # >>> SOLUTION
    out = (np.asarray(a, dtype=float) + np.pi) % (2.0 * np.pi) - np.pi  # [-pi, pi)
    return float(out) if out.ndim == 0 else out
    # <<< SOLUTION


def motion_model(s, u, dt: float) -> np.ndarray:
    # >>> SOLUTION
    x, y, th = np.asarray(s, dtype=float)
    v, w = np.asarray(u, dtype=float)
    return np.array([x + v * dt * np.cos(th), y + v * dt * np.sin(th), wrap_angle(th + w * dt)])
    # <<< SOLUTION


def motion_jacobian(s, u, dt: float) -> np.ndarray:
    # >>> SOLUTION
    th, v = float(s[2]), float(u[0])
    # Only the position depends on the heading: rotating the step v dt by d(theta) moves it sideways.
    return np.array(
        [
            [1.0, 0.0, -v * dt * np.sin(th)],
            [0.0, 1.0, v * dt * np.cos(th)],
            [0.0, 0.0, 1.0],
        ]
    )
    # <<< SOLUTION


def measurement_model(s, landmarks) -> np.ndarray:
    # >>> SOLUTION
    s = np.asarray(s, dtype=float)
    d = np.asarray(landmarks, dtype=float).reshape(-1, 2) - s[:2]  # (K, 2): robot -> landmark
    rng = np.hypot(d[:, 0], d[:, 1])
    bearing = wrap_angle(np.arctan2(d[:, 1], d[:, 0]) - s[2])  # atan2, not atan: all four quadrants
    return np.stack([rng, bearing], axis=1)
    # <<< SOLUTION


def measurement_jacobian(s, landmarks) -> np.ndarray:
    # >>> SOLUTION
    s = np.asarray(s, dtype=float)
    d = np.asarray(landmarks, dtype=float).reshape(-1, 2) - s[:2]
    dx, dy = d[:, 0], d[:, 1]
    q = dx**2 + dy**2
    r = np.sqrt(q)
    H = np.zeros((len(d), 2, 3))  # (landmark, [range, bearing], [x, y, theta])
    H[:, 0, 0], H[:, 0, 1] = -dx / r, -dy / r  # moving the robot towards the landmark shortens the range
    H[:, 1, 0], H[:, 1, 1] = dy / q, -dx / q  # bearing sensitivity ~ 1 / range: near landmarks = strong nonlinearity
    H[:, 1, 2] = -1.0  # turning left by d(theta) moves every landmark right by d(theta)
    return H.reshape(-1, 3)  # rows: range_0, bearing_0, range_1, bearing_1, ...
    # <<< SOLUTION


class EKF:
    def __init__(self, x0, P0, Q, R, landmarks):
        # >>> SOLUTION
        self.x = np.array(x0, dtype=float)  # np.array copies: the caller's x0 / P0 are not aliased
        self.P = np.array(P0, dtype=float)
        self.Q = np.asarray(Q, dtype=float)
        self.R = np.asarray(R, dtype=float)
        self.landmarks = np.asarray(landmarks, dtype=float).reshape(-1, 2)
        self.y = None
        self.S = None
        # === STUB
        # # TODO: self.x, self.P = float COPIES of x0, P0; store Q, R and landmarks (K, 2) as float arrays;
        # # self.y = self.S = None (set by update: last innovation and its covariance)
        # raise NotImplementedError
        # <<< SOLUTION

    def predict(self, u, dt: float) -> np.ndarray:
        # >>> SOLUTION
        F = motion_jacobian(self.x, u, dt)  # linearise at the current estimate, BEFORE moving it
        self.x = motion_model(self.x, u, dt)  # the mean goes through the exact nonlinear model
        P = F @ self.P @ F.T + self.Q
        self.P = 0.5 * (P + P.T)
        return self.x
        # <<< SOLUTION

    def update(self, z) -> np.ndarray:
        # >>> SOLUTION
        z = np.asarray(z, dtype=float).reshape(-1)  # (2K,) interleaved (range, bearing) pairs
        L, P = self.landmarks, self.P
        H = measurement_jacobian(self.x, L)
        y = z - measurement_model(self.x, L).ravel()
        y[1::2] = wrap_angle(y[1::2])  # bearing residuals live on the circle
        R_all = np.kron(np.eye(len(L)), self.R)  # block-diagonal: independent landmarks
        S = H @ P @ H.T + R_all
        K = np.linalg.solve(S, H @ P).T  # K = P H^T S^-1 (S and P symmetric)
        x = self.x + K @ y
        x[2] = wrap_angle(x[2])
        A = np.eye(3) - K @ H
        P = A @ P @ A.T + K @ R_all @ K.T  # Joseph form: stays symmetric PSD under rounding
        self.x, self.P = x, 0.5 * (P + P.T)
        self.y, self.S = y, S
        return self.x
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: predict O(1) (3x3 matrices); update O(K) to build H plus O(K^3) for the solve with the
#   (2K, 2K) matrix S. With many landmarks, process them sequentially (K updates with 2x2 S) or use
#   the information form; sequential updates re-linearise at each intermediate estimate, so they
#   give slightly different (usually slightly better) results than the batch update here.
# * The EKF recipe: push the MEAN through the exact nonlinear f and h, push the COVARIANCE through
#   their Jacobians evaluated at the current estimate (F at the posterior before predict, H at the
#   prior after predict). Everything else is rl09.
# * Common bugs: (1) not wrapping the bearing innovation: a landmark near +-pi behind the robot gives
#   y ~ +-2 pi and the heading jumps by radians; (2) theta drifting outside [-pi, pi] (harmless for
#   cos/sin, but it breaks innovations, comparisons and logging); (3) computing F after moving x;
#   (4) atan instead of atan2; (5) forgetting the -1 in the bearing row (the bearing depends on
#   theta directly); (6) stacking all ranges then all bearings in H while z.ravel() interleaves them,
#   or building R_all with np.kron(R, I) instead of np.kron(I, R): H, y and R_all must use ONE order.
# * Linearisation error: the EKF is exact only if f and h are linear over the spread of the belief.
#   Bearings to NEAR landmarks (|dH| ~ 1 / range^2) and large heading uncertainty (the "banana"-shaped
#   true posterior of dead reckoning) break this: the EKF becomes overconfident (P too small),
#   rejects good measurements and can diverge. Remedies: iterated EKF (re-linearise the update at the
#   new estimate: Gauss-Newton on the MAP objective), inflate Q, or a better approximation.
# * UKF alternative: 2n + 1 sigma points matched to (x, P), pushed through the exact f and h, then
#   refit mean and covariance. Second-order accurate, no Jacobians, similar cost for n = 3. With
#   angles, the weighted mean of sigma points must be a CIRCULAR mean (atan2 of weighted sin and cos)
#   and residuals must be wrapped. Particle filters handle multimodal beliefs (global localisation,
#   kidnapped robot) at a much higher cost.
# * Consistency checks (interview follow-up "how do you know your filter is right?"):
#   NEES = e^T P^-1 e with e = x_true - x (wrap the angle) is chi^2(3) if the filter is consistent;
#   average it over time / Monte Carlo runs in simulation (the tests require mean NEES < 3 x 3).
#   Online, with no ground truth: NIS = y^T S^-1 y ~ chi^2(2K). Mean NIS >> 2K: overconfident (Q or R
#   too small, linearisation error, bad model). Mean NIS << 2K: too conservative. Also check that
#   innovations are white (no autocorrelation).
# * Runtime monitoring: NIS is the Mahalanobis distance of the new
#   observation under the filter's own predictive distribution N(h(x), S): exactly the Mahalanobis
#   OoD score, with a covariance that is updated every step. Chi^2 gating (reject a measurement with
#   NIS > chi^2_{2K, 0.999}) is innovation-based anomaly detection: spoofed GNSS, a moved landmark,
#   wheel slip, a kidnapped robot. Per-landmark gating isolates the faulty sensor; a windowed sum
#   or CUSUM of NIS catches slow drifts that no single step flags. When the Gaussian assumption is
#   doubtful, calibrate the threshold empirically (conformal) instead of trusting chi^2. The tests
#   check that a 1.5 m spoofed range raises the NIS far above the chi^2 threshold.
# * Process noise in control space (Probabilistic Robotics): odometry noise M = diag(sigma_v^2,
#   sigma_w^2) enters as Q = V M V^T with V = d f / d u = [[dt cos, 0], [dt sin, 0], [0, dt]]; it is
#   rank-2 and state-dependent. A constant diagonal Q (as in the tests) is a slightly conservative
#   approximation.
# * Follow-ups: EKF-SLAM (append landmark positions to the state: P becomes (3 + 2K)^2 and each update
#   costs O(K^2)); unknown data association (nearest neighbour in Mahalanobis distance with gating);
#   why not just triangulate each step (no prior, no fusion with odometry, degenerate geometry).
# * Related: rl09 (linear KF, Joseph form), rl11 (rotations and frames), rl10 (LQR, the dual problem).
# <<< HIDE
