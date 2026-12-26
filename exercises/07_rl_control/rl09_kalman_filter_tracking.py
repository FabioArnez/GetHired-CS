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
    # TODO: your code here
    raise NotImplementedError


class KalmanFilter:
    def __init__(self, F, H, Q, R, x0, P0):
        # TODO: store F, H, Q, R as float arrays; self.x and self.P as COPIES of x0 and P0; self.K = None
        raise NotImplementedError

    def predict(self) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError

    def update(self, z) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError
