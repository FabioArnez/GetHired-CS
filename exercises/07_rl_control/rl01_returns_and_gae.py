"""rl01 · Discounted Returns and GAE  (medium · 20 min)

Skills: backward recursions, episode-boundary masks, vectorising over envs    Similar: PPO/A2C rollout code
Why it matters: every on-policy agent (A2C, PPO) turns a rollout into advantages with exactly this
loop, and an off-by-one in the `dones` mask silently leaks value across episodes. Interviewers use it
to check that you know what GAE interpolates between and can write the recursion without a reference.

Problem
-------
A rollout of length T is stored time-major: `rewards[t]`, `values[t]`, `dones[t]` for t = 0..T-1,
either 1-D (T,) for one environment or 2-D (T, N) for N parallel environments (each column is an
independent stream). Convention for `dones` (bool or 0/1):

    dones[t] = 1  means the episode TERMINATED with the transition taken at step t:
                  r_t was its last reward, nothing after step t belongs to it, and you must NOT
                  bootstrap across it. Row t+1 (if any) is the first step of a new episode.

`last_value` is V(s_T), the critic's value of the observation reached after the last stored step,
shape () or (N,). It is used only if the rollout was cut off mid-episode (dones[T-1] = 0).

1. `discounted_returns(rewards, dones, gamma, last_value=0.0)` -> G, same shape as `rewards`:
       G_t = r_t + gamma * (1 - d_t) * G_{t+1},        with G_T = last_value.
2. `gae(rewards, values, dones, last_value, gamma, lam)` -> (advantages, returns):
       delta_t = r_t + gamma * (1 - d_t) * V_{t+1} - V_t      (V_T = last_value)
       A_t     = delta_t + gamma * lam * (1 - d_t) * A_{t+1}  (A_T = 0)
       returns = advantages + values        (the regression targets for the critic)

Return float64 NumPy arrays. Do not modify the inputs.

Examples
--------
    discounted_returns([1, 1, 1], dones=[0, 0, 1], gamma=0.5)                  -> [1.75, 1.5, 1.0]
    discounted_returns([1, 1, 1, 1], [0, 1, 0, 0], gamma=0.9, last_value=10)   -> [1.9, 1.0, 10.0, 10.0]
    gae(r, v, d, lv, gamma, lam=1.0)[0]  == discounted_returns(r, d, gamma, lv) - v   (Monte Carlo)
    gae(r, v, d, lv, gamma, lam=0.0)[0]  == one-step TD errors delta_t

Shapes
------
    rewards, values, dones: (T,) or (T, N)      last_value: scalar or (N,)
    outputs: same shape as rewards

Aim for
-------
One backward loop over time (T iterations), vectorised over the N environments. O(T * N).
"""

from __future__ import annotations

import numpy as np


def discounted_returns(rewards, dones, gamma: float, last_value=0.0) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def gae(rewards, values, dones, last_value, gamma: float, lam: float) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
