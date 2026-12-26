"""rl02 · Value Iteration and Policy Iteration  (medium · 30 min)

Skills: Bellman backups as array ops, exact policy evaluation, contraction       Similar: Sutton & Barto ch. 4
Why it matters: dynamic programming is the backbone of every RL derivation (Q-learning, DQN, actor-
critic all approximate a Bellman backup). Writing both algorithms on (S, A, S') arrays checks that
you can move between the maths and vectorised code, and explain why they converge.

Problem
-------
A finite MDP with S states and A actions is given as arrays:

    P[s, a, s']  probability of moving to s' after taking a in s   (each P[s, a] sums to 1)
    R[s, a]      expected immediate reward for taking a in s
    gamma        discount factor in [0, 1)

A deterministic policy is an int array `policy` of shape (S,), policy[s] = the action taken in s.
Implement, with NumPy:

1. `policy_evaluation(P, R, gamma, policy) -> V` (S,): the exact value V^pi, obtained by solving
   the linear Bellman system  V = R_pi + gamma * P_pi V  (no iteration).
2. `value_iteration(P, R, gamma, tol=1e-10, max_iters=100_000) -> (V, policy)`: repeat the Bellman
   optimality backup  V <- max_a [R + gamma * P V]  until max |V_new - V| < tol; return the final V
   and the greedy policy argmax_a Q(s, a).
3. `policy_iteration(P, R, gamma) -> (V, policy)`: start from policy = all zeros; alternate exact
   evaluation and greedy improvement until the policy no longer changes. Return V^pi and pi.

Both methods must return (numerically) the same V*. When several actions tie, any of them is
fine: the tests check that your policy is greedy and achieves V*, not a specific tie-break.

Examples
--------
    Two states, one action each: 0 -> 1 (reward 1), 1 -> 1 (reward 0), gamma = 0.9
    policy_evaluation(P, R, 0.9, np.array([0, 0]))  ->  [1.0, 0.0]

    Deterministic gridworld, reward -1 per move until the absorbing goal:
    V*(s) = -(1 - gamma^d) / (1 - gamma), d = shortest-path distance from s to the goal.

Shapes
------
    P (S, A, S)   R (S, A)   Q = R + gamma * P @ V  -> (S, A)   V, policy (S,)

Aim for
-------
No Python loops over states or actions: Q for all (s, a) in one expression (P @ V or einsum).
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Q-values for every (s, a) at once: Q = R + gamma * (P @ V). P @ V contracts the last axis (s') "
    "and gives an (S, A) array. The greedy policy is Q.argmax(axis=1).",
    "Policy evaluation: pick the rows of the chosen actions, P_pi = P[np.arange(S), policy] (S, S) and "
    "R_pi = R[np.arange(S), policy] (S,), then solve (I - gamma * P_pi) V = R_pi with np.linalg.solve.",
    "Policy iteration: loop { V = evaluate(pi); Q = R + gamma * P @ V; new = Q.argmax(1); keep the old "
    "action where it is already (within 1e-12 of) the best, so ties cannot make you cycle; stop when "
    "new == pi }.",
]
# <<< HIDE


def policy_evaluation(P: np.ndarray, R: np.ndarray, gamma: float, policy: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    S = P.shape[0]
    idx = np.arange(S)
    P_pi = P[idx, policy]  # (S, S): row s is the next-state distribution under pi
    R_pi = R[idx, policy]  # (S,)
    # V = R_pi + gamma P_pi V  <=>  (I - gamma P_pi) V = R_pi; invertible for gamma < 1.
    return np.linalg.solve(np.eye(S) - gamma * P_pi, R_pi)
    # <<< SOLUTION


def value_iteration(
    P: np.ndarray, R: np.ndarray, gamma: float, tol: float = 1e-10, max_iters: int = 100_000
) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    V = np.zeros(P.shape[0])
    for _ in range(max_iters):
        Q = R + gamma * (P @ V)  # (S, A): Bellman optimality backup for every (s, a)
        V_new = Q.max(axis=1)
        done = np.max(np.abs(V_new - V)) < tol
        V = V_new
        if done:
            break
    policy = (R + gamma * (P @ V)).argmax(axis=1)
    return V, policy
    # <<< SOLUTION


def policy_iteration(P: np.ndarray, R: np.ndarray, gamma: float) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    S = P.shape[0]
    idx = np.arange(S)
    policy = np.zeros(S, dtype=np.int64)
    while True:
        V = policy_evaluation(P, R, gamma, policy)
        Q = R + gamma * (P @ V)
        best = Q.argmax(axis=1)
        # Only switch when strictly better: with ties, flipping between equally good actions
        # would never terminate.
        improve = Q[idx, best] > Q[idx, policy] + 1e-12
        if not improve.any():
            return V, policy
        policy = np.where(improve, best, policy)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost per iteration: value iteration O(S^2 A) (the P @ V product); policy iteration adds an
#   O(S^3) linear solve but typically converges in a handful of iterations (it is Newton's method on
#   the Bellman equation), while value iteration needs O(log(1/tol) / log(1/gamma)) sweeps.
# * Why value iteration converges: the Bellman optimality operator is a gamma-contraction in the
#   sup norm, so V_k -> V* geometrically (Banach fixed point). Stopping rule bound:
#   ||V_{k+1} - V*||_inf <= gamma / (1 - gamma) * ||V_{k+1} - V_k||_inf. With gamma = 0.99 the
#   factor is 99: a tolerance of 1e-10 on the update is ~1e-8 on the value.
# * Why policy iteration terminates: each improvement step gives V^{pi'} >= V^{pi} (policy
#   improvement theorem) with strict improvement somewhere unless pi is optimal; there are finitely
#   many deterministic policies (A^S), so it stops. Without the "strictly better" rule it can
#   cycle forever between tied actions.
# * Pitfalls: using P[s, a] rows that do not sum to 1; taking argmax over the wrong axis; returning
#   V from the step BEFORE the last backup together with a policy computed from a different V;
#   inverting (I - gamma P_pi) explicitly (use solve).
# * Follow-ups: "What if you don't know P and R?" -> sample-based versions: TD / Q-learning (rl03).
#   "Modified policy iteration": k sweeps of iterative evaluation instead of the exact solve (k = 1
#   is value iteration). "Continuous states?" -> fitted value iteration / DQN (rl06), or LQR where
#   the Bellman backup stays quadratic and is solved exactly (rl10).
# <<< HIDE
