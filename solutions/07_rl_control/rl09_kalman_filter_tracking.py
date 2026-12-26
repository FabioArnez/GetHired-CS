"""rl09 · Kalman Filter for Constant-Velocity Tracking  (medium · 30 min)

Skills: linear-Gaussian filtering, predict/update, Joseph-form covariance     Similar: Probabilistic Robotics ch. 3
Why it matters: drones and mobile robots estimate their state with Kalman filters (PX4's EKF2 fuses
IMU, GPS, baro and vision). Writing predict/update from memory, explaining each matrix, and knowing
why covariances lose symmetry in floating point are standard robotics interview material. It is also
exact Bayesian inference, which connects directly to world models and active inference.

Problem
-------
1. `constant_velocity_model(dt, q, r) -> (F, H, Q, R)` for a 2-D target with state
   x = [px, py, vx, vy] observed through noisy positions z = [px, py] + noise:
       F = [[I, dt*I], [0, I]]           (4, 4)   positions integrate velocities
       H = [I, 0]                        (2, 4)   we only measure positions
       Q = q * [[dt^4/4 I, dt^3/2 I],   (4, 4)   random acceleration with variance q, held constant
                [dt^3/2 I, dt^2   I]]             over each step ("discrete white-noise acceleration")
       R = r * I                         (2, 2)   measurement noise variance r
   with I the 2x2 identity.

2. `KalmanFilter(F, H, Q, R, x0, P0)` for x_{t+1} = F x_t + w, w ~ N(0, Q);  z_t = H x_t + v, v ~ N(0, R).
   Attributes `x` (n,) and `P` (n, n) hold the current Gaussian belief N(x, P); `K` holds the gain
   of the last update (None before the first one). Keep the model in attributes `F`, `H`, `Q`, `R`
   and read them at every call, so a caller can change them between steps (time-varying models).
   - `predict() -> x`:  x <- F x,  P <- F P F^T + Q
   - `update(z) -> x`:  y = z - H x (innovation),  S = H P H^T + R,  K = P H^T S^{-1},
                        x <- x + K y,  P <- (I - K H) P (I - K H)^T + K R K^T   (Joseph form)
   Use np.linalg.solve rather than an explicit inverse. Copy the inputs (do not alias x0, P0).

`simulate_cv_track(...)` (given) samples a true trajectory and its noisy measurements.

Examples
--------
    constant_velocity_model(dt=1.0, q=1.0, r=4.0)[0]  ->  [[1,0,1,0],[0,1,0,1],[0,0,1,0],[0,0,0,1]]
    Scalar random walk (F = H = 1, Q = q, R = r): the gain converges to K = P / (P + r) with the
    prior variance P = (q + sqrt(q^2 + 4 q r)) / 2 (the fixed point of the Riccati recursion).

Shapes
------
    x (n,)   P, F, Q (n, n)   H (m, n)   R, S (m, m)   K (n, m)   z, y (m,)

Aim for
-------
O(n^3 + m^3) per step. Keep P symmetric positive semi-definite over thousands of steps.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "constant_velocity_model: build 2x2 blocks with np.block([[I, dt * I], [Z, I]]) and np.hstack([I, Z]); "
    "Q is q * np.block([[dt**4 / 4 * I, dt**3 / 2 * I], [dt**3 / 2 * I, dt**2 * I]]).",
    "update: S is (m, m) and symmetric, so K = P H^T S^{-1} = np.linalg.solve(S, H @ P).T (solve for "
    "S K^T = H P^T and transpose; P is symmetric).",
    "Joseph form: A = I - K H; P = A @ P @ A.T + K @ R @ K.T. It is algebraically equal to (I - K H) P for "
    "the optimal K but stays symmetric PSD under rounding. Symmetrise with 0.5 * (P + P.T) for good measure.",
]
# <<< HIDE


def simulate_cv_track(
    n_steps: int, dt: float, q: float, r: float, rng: np.random.Generator, x0=(0.0, 0.0, 1.0, 0.5)
) -> tuple[np.ndarray, np.ndarray]:
    """Sample a constant-velocity trajectory: returns (true states (n_steps, 4), measurements (n_steps, 2))."""
    x = np.asarray(x0, dtype=float)
    states, meas = np.empty((n_steps, 4)), np.empty((n_steps, 2))
    for t in range(n_steps):
        acc = rng.normal(scale=np.sqrt(q), size=2)  # piecewise-constant random acceleration
        x = np.concatenate([x[:2] + dt * x[2:] + 0.5 * dt**2 * acc, x[2:] + dt * acc])
        states[t] = x
        meas[t] = x[:2] + rng.normal(scale=np.sqrt(r), size=2)
    return states, meas


def constant_velocity_model(dt: float, q: float, r: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    I, Z = np.eye(2), np.zeros((2, 2))
    F = np.block([[I, dt * I], [Z, I]])
    H = np.hstack([I, Z])
    # G = [dt^2/2, dt]^T maps a constant acceleration over the step into (position, velocity);
    # Q = q * G G^T per axis.
    Q = q * np.block([[dt**4 / 4 * I, dt**3 / 2 * I], [dt**3 / 2 * I, dt**2 * I]])
    R = r * I
    return F, H, Q, R
    # <<< SOLUTION


class KalmanFilter:
    def __init__(self, F, H, Q, R, x0, P0):
        # >>> SOLUTION
        self.F, self.H = np.asarray(F, dtype=float), np.asarray(H, dtype=float)
        self.Q, self.R = np.asarray(Q, dtype=float), np.asarray(R, dtype=float)
        self.x = np.array(x0, dtype=float)  # np.array copies: the caller's x0 is not aliased
        self.P = np.array(P0, dtype=float)
        self.K = None
        # === STUB
        # # TODO: store F, H, Q, R as float arrays; self.x and self.P as COPIES of x0 and P0; self.K = None
        # raise NotImplementedError
        # <<< SOLUTION

    def predict(self) -> np.ndarray:
        # >>> SOLUTION
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q  # uncertainty grows by the process noise
        return self.x
        # <<< SOLUTION

    def update(self, z) -> np.ndarray:
        # >>> SOLUTION
        z = np.asarray(z, dtype=float)
        H, R, P = self.H, self.R, self.P
        y = z - H @ self.x  # innovation: what the measurement tells us that the prediction did not
        S = H @ P @ H.T + R  # its covariance
        K = np.linalg.solve(S, H @ P).T  # K = P H^T S^{-1}, using S = S^T and P = P^T
        self.x = self.x + K @ y
        A = np.eye(P.shape[0]) - K @ H
        P = A @ P @ A.T + K @ R @ K.T  # Joseph form: symmetric PSD even with rounding errors
        self.P = 0.5 * (P + P.T)
        self.K = K
        return self.x
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: predict O(n^3) (F P F^T), update O(n^2 m + m^3). For tracking n = 4, m = 2: trivial.
# * The filter IS recursive Bayesian inference: predict = Chapman-Kolmogorov (push the belief through
#   the dynamics), update = Bayes' rule with a Gaussian likelihood. For linear-Gaussian models both
#   steps stay Gaussian, so (x, P) is the exact posterior and the Kalman estimate is the MMSE
#   estimator. With F = I and Q = 0 it reproduces the batch Gaussian posterior (the tests check this).
#   The innovation y is a prediction error weighted by the precision via K: the same structure as
#   predictive coding, where top-down predictions are corrected by precision-weighted errors, and
#   the state-estimation half of active inference (minimising variational free energy over states is
#   exactly Kalman filtering in the linear-Gaussian case). A JEPA-style world model plays the role of
#   F, but learned and in a latent space.
# * Why Joseph form: P <- (I - K H) P is correct only for the optimal K and in exact arithmetic; with
#   rounding it can lose symmetry and positive definiteness (then the filter diverges, e.g. negative
#   variances). The Joseph form is a sum of PSD terms. Square-root / UD filters go further.
# * Tuning intuition: K -> 0 when R >> P (trust the model), K -> H^+ when R << P (trust the sensor).
#   q too small -> the filter lags manoeuvres; q too large -> noisy estimates. Check consistency with
#   the normalised innovation squared y^T S^{-1} y ~ chi^2(m).
# * EKF in one paragraph: for nonlinear x' = f(x), z = h(x), propagate the mean through f and h and
#   the covariance through their Jacobians F = df/dx, H = dh/dx evaluated at the current estimate.
#   Cheap and standard (PX4's EKF2, visual-inertial odometry), but a first-order approximation: it can
#   be overconfident and diverge when the nonlinearity is strong relative to the uncertainty.
# * UKF in one paragraph: instead of Jacobians, pick 2n + 1 sigma points that match the mean and
#   covariance, push them through the exact nonlinear f and h, and refit mean and covariance
#   (unscented transform). Accurate to second order, no derivatives needed, similar cost; the particle
#   filter is the non-parametric extreme for multimodal beliefs.
# * Pitfalls: np.linalg.inv(S) instead of solve; forgetting + Q or + R; mixing up the prior (after
#   predict) and posterior (after update) covariance; aliasing x0/P0 so the caller's arrays change.
# * Duality: the Kalman gain recursion is the LQR Riccati recursion (rl10) run forward in time with
#   (A, B, Q, R) -> (F^T, H^T, Q, R).
# <<< HIDE
