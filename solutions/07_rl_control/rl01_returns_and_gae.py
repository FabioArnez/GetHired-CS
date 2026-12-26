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

# >>> HIDE
HINTS = [
    "Both quantities are defined by a recursion that looks one step into the FUTURE, so loop t from "
    "T-1 down to 0 and carry the 'next' value in a variable (initialised to last_value, or 0 for A).",
    "The mask (1 - dones[t]) multiplies everything that comes from step t+1: it cuts the bootstrap AND "
    "the advantage carry at an episode end. Convert dones to float once: not_done = 1.0 - dones.",
    "For GAE: next_value = last_value, next_adv = 0; for t in reversed(range(T)): "
    "delta = r[t] + gamma * nd[t] * next_value - v[t]; adv[t] = delta + gamma * lam * nd[t] * next_adv; "
    "next_value, next_adv = v[t], adv[t]. Then returns = adv + values.",
]
# <<< HIDE


def discounted_returns(rewards, dones, gamma: float, last_value=0.0) -> np.ndarray:
    # >>> SOLUTION
    rewards = np.asarray(rewards, dtype=np.float64)
    not_done = 1.0 - np.asarray(dones, dtype=np.float64)
    out = np.empty_like(rewards)
    # G_T = last_value; broadcasting handles scalar or (N,) last_value.
    running = np.broadcast_to(np.asarray(last_value, dtype=np.float64), rewards.shape[1:]).copy()
    for t in reversed(range(rewards.shape[0])):
        running = rewards[t] + gamma * not_done[t] * running  # the mask resets at episode ends
        out[t] = running
    return out
    # <<< SOLUTION


def gae(rewards, values, dones, last_value, gamma: float, lam: float) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    rewards = np.asarray(rewards, dtype=np.float64)
    values = np.asarray(values, dtype=np.float64)
    not_done = 1.0 - np.asarray(dones, dtype=np.float64)
    adv = np.empty_like(rewards)
    next_value = np.broadcast_to(np.asarray(last_value, dtype=np.float64), rewards.shape[1:]).copy()
    next_adv = np.zeros(rewards.shape[1:])
    for t in reversed(range(rewards.shape[0])):
        # one-step TD error; no bootstrap from V_{t+1} if the episode ended at t
        delta = rewards[t] + gamma * not_done[t] * next_value - values[t]
        next_adv = delta + gamma * lam * not_done[t] * next_adv
        adv[t] = next_adv
        next_value = values[t]
    return adv, adv + values
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(T * N) time, O(T * N) memory. The loop over T is inherently sequential (a linear
#   recurrence); it can be written as a reverse discounted cumsum per episode, but the loop is what
#   every library does and what an interviewer expects.
# * What GAE interpolates: A^GAE(lam) = sum_k (gamma * lam)^k delta_{t+k}.
#     lam = 0 -> A_t = delta_t: low variance, biased if V is wrong (pure TD(0)).
#     lam = 1 -> A_t = G_t - V_t: unbiased Monte Carlo advantage, high variance.
#   Typical PPO settings: gamma = 0.99, lam = 0.95. `returns = A + V` is the TD(lam) return, the
#   critic's regression target.
# * Termination vs truncation (the most common real bug): if an episode is cut by a TIME LIMIT, the
#   state is not terminal and you should still bootstrap from V(s_{t+1}) of the truncated state. With a
#   single `dones` flag you cannot tell them apart; Gymnasium returns `terminated` and `truncated`
#   separately. A common fix: when truncated, add gamma * V(final_obs) to r_t and treat it as done.
# * Other conventions exist: CleanRL stores `next_done` (the done flag of the observation at t+1) and
#   SB3 stores `episode_starts`. Always say out loud which one you use; being off by one mixes the
#   last step of one episode with the first step of the next.
# * Pitfalls: forgetting the mask on the advantage carry (not only on the bootstrap); using values[t+1]
#   across a boundary; integer dtype for rewards (G silently truncated); modifying inputs in place.
# * Follow-ups: advantage normalisation per minibatch (rl04, rl05); why subtracting V reduces variance
#   without bias (rl04 Notes); n-step returns are GAE with a truncated sum.
# <<< HIDE
