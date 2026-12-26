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

# >>> HIDE
HINTS = [
    "Guess V_{t+1}(x) = x^T P_{t+1} x. Then V_t(x) = min_u x^T Q x + u^T R u + (A x + B u)^T P_{t+1} (A x + B u), "
    "a quadratic in u: set the gradient to zero and you get u = -K_t x with the K_t in the statement.",
    "Code the backward loop: P[T] = Qf; for t in reversed(range(T)): Pn = P[t + 1]; "
    "K[t] = np.linalg.solve(R + B.T @ Pn @ B, B.T @ Pn @ A); P[t] = Q + A.T @ Pn @ (A - B @ K[t]).",
    "Infinite horizon: reuse the one-step update in a while loop; compare successive P with a relative "
    "tolerance; symmetrize with 0.5 * (P + P.T) to stop rounding errors from accumulating.",
]
# <<< HIDE


def double_integrator(dt: float) -> tuple[np.ndarray, np.ndarray]:
    """x = [position, velocity], u = force on a unit mass (exact discretization for constant u)."""
    A = np.array([[1.0, dt], [0.0, 1.0]])
    B = np.array([[0.5 * dt**2], [dt]])
    return A, B


def lqr_finite_horizon(
    A: np.ndarray, B: np.ndarray, Q: np.ndarray, R: np.ndarray, Qf: np.ndarray, T: int
) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    n, m = B.shape
    K = np.zeros((T, m, n))
    P = np.zeros((T + 1, n, n))
    P[T] = Qf
    for t in reversed(range(T)):
        Pn = P[t + 1]
        # minimize the quadratic in u: (R + B^T Pn B) u = -B^T Pn A x
        K[t] = np.linalg.solve(R + B.T @ Pn @ B, B.T @ Pn @ A)
        Pt = Q + A.T @ Pn @ (A - B @ K[t])
        P[t] = 0.5 * (Pt + Pt.T)  # symmetric in exact arithmetic; keep it so numerically
    return K, P
    # <<< SOLUTION


def lqr_infinite_horizon(
    A: np.ndarray, B: np.ndarray, Q: np.ndarray, R: np.ndarray, tol: float = 1e-10, max_iters: int = 100_000
) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    P = np.array(Q, dtype=float)
    for _ in range(max_iters):
        K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
        P_new = Q + A.T @ P @ (A - B @ K)
        P_new = 0.5 * (P_new + P_new.T)
        converged = np.max(np.abs(P_new - P)) < tol * max(1.0, np.max(np.abs(P_new)))
        P = P_new
        if converged:
            break
    K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)  # gain consistent with the returned P
    return K, P
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Derivation (say it at the whiteboard): with V_{t+1}(x) = x^T P x,
#     V_t(x) = min_u [x^T Q x + u^T R u + (Ax + Bu)^T P (Ax + Bu)].
#   Gradient in u: 2 R u + 2 B^T P (Ax + Bu) = 0  =>  u* = -(R + B^T P B)^{-1} B^T P A x = -K x.
#   Substituting back keeps V_t quadratic: P_t = Q + A^T P A - A^T P B K = Q + A^T P (A - B K).
#   So LQR is value iteration (rl02) where the value function stays in a finite-dimensional family.
# * Convergence of the infinite-horizon iteration needs (A, B) stabilizable and (A, Q^{1/2})
#   detectable; then the DARE has a unique PSD stabilizing solution and the closed loop A - B K has
#   spectral radius < 1. Production code uses scipy.linalg.solve_discrete_are (Schur methods).
# * Cost: O(T (n^3 + m^3)); the iteration count for the infinite horizon depends on how close the
#   closed-loop poles are to the unit circle.
# * Tuning: Q/R trade tracking against effort. Scaling Q and R together changes nothing; increasing R
#   gives gentler controls and slower convergence. Tracking a reference: regulate the error state,
#   or augment the state with an integrator (LQI) to remove steady-state error.
# * Beyond LQR: iLQR/DDP linearize nonlinear dynamics (and quadratize the cost) around a nominal
#   trajectory, run this backward pass, roll forward, and repeat. MPC re-solves a finite-horizon
#   problem at every step from the current state and applies only the first control; with
#   constraints it becomes a QP. Sampling-based MPC (CEM, MPPI) replaces the backward pass by
#   sampling action sequences under a learned model (see the planners in track 05).
# * Duality with the Kalman filter (rl09): the filter's covariance recursion is this Riccati
#   recursion forward in time with A -> F^T, B -> H^T.
# * Pitfalls: u = +K x (sign); indexing K[t] with P[t] instead of P[t + 1]; inverting instead of
#   solving; stopping on an absolute tolerance when P is large.
# <<< HIDE
