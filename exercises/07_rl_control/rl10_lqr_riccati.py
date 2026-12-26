"""rl10 · LQR via the Riccati Recursion  (hard · 35 min)

Skills: DP with quadratic value functions, Riccati recursion, stability checks     Similar: LQR, iLQR, MPC
Why it matters: LQR is the one continuous control problem with an exact Bellman solution, and it is
the inner loop of iLQR, DDP and many MPC solvers. Deriving the backward recursion (value function
x^T P x, minimize over u, read off K) is a classic robotics and model-based-RL interview question;
it also shows you can connect RL's Bellman equations to control.

Problem
-------
Discrete-time linear dynamics x_{t+1} = A x_t + B u_t with quadratic cost

    J = sum_{t=0}^{T-1} (x_t^T Q x_t + u_t^T R u_t) + x_T^T Qf x_T,     Q, Qf PSD, R positive definite.

1. `lqr_finite_horizon(A, B, Q, R, Qf, T) -> (K, P)`: the backward Riccati recursion
       P_T = Qf
       K_t = (R + B^T P_{t+1} B)^{-1} B^T P_{t+1} A
       P_t = Q + A^T P_{t+1} (A - B K_t)
   for t = T-1, ..., 0. Return K of shape (T, m, n) (the optimal control is u_t = -K[t] @ x_t) and
   P of shape (T+1, n, n) (the optimal cost-to-go from x at time t is x^T P[t] x).
2. `lqr_infinite_horizon(A, B, Q, R, tol=1e-10, max_iters=100_000) -> (K, P)`: iterate the same
   recursion starting from P = Q until max |P_new - P| < tol * max(1, max |P|); return the stationary
   gain K (m, n) and P (n, n), which solve the discrete algebraic Riccati equation (DARE)
       P = Q + A^T P A - A^T P B (R + B^T P B)^{-1} B^T P A.

`double_integrator(dt)` (given) returns (A, B) for a point mass with state [position, velocity] and
force input, as in rl08.

Examples
--------
    Scalar system A = B = Q = R = 1: the DARE reads P = 1 + P - P^2 / (1 + P), so
    P = (1 + sqrt 5) / 2 = 1.618 (the golden ratio) and K = P / (1 + P) = 0.618.
    Finite horizon T = 1 with Qf = 0: K[0] = 0 (the last control only costs, nothing to gain).

Shapes
------
    A, Q, Qf, P (n, n)   B (n, m)   R (m, m)   K (m, n)   finite horizon: K (T, m, n), P (T+1, n, n)

Aim for
-------
O(T (n^3 + m^3)). Use np.linalg.solve, not inv. Symmetrize P after each step.
"""

from __future__ import annotations

import numpy as np


def double_integrator(dt: float) -> tuple[np.ndarray, np.ndarray]:
    """x = [position, velocity], u = force on a unit mass (exact discretization for constant u)."""
    A = np.array([[1.0, dt], [0.0, 1.0]])
    B = np.array([[0.5 * dt**2], [dt]])
    return A, B


def lqr_finite_horizon(
    A: np.ndarray, B: np.ndarray, Q: np.ndarray, R: np.ndarray, Qf: np.ndarray, T: int
) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def lqr_infinite_horizon(
    A: np.ndarray, B: np.ndarray, Q: np.ndarray, R: np.ndarray, tol: float = 1e-10, max_iters: int = 100_000
) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
