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


def policy_evaluation(P: np.ndarray, R: np.ndarray, gamma: float, policy: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def value_iteration(
    P: np.ndarray, R: np.ndarray, gamma: float, tol: float = 1e-10, max_iters: int = 100_000
) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def policy_iteration(P: np.ndarray, R: np.ndarray, gamma: float) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
