"""db09 · GAE Off by One (3 bugs)  (medium · 25 min)

Skills: generalised advantage estimation, episode boundaries, indexing      Similar: GAE (Schulman et al., 2016), PPO
Why it matters: GAE is ten lines that every PPO implementation gets wrong at least once, and the bugs
do not crash: PPO still "learns", just worse. RL and robotics interviews use it because it tests
careful indexing and whether you know what the value targets should be.

The situation
-------------
`compute_gae(rewards, values, dones, last_value, gamma, lam, normalize=False)` for one rollout of
length T (float tensors of shape (T,)):

  * values[t] = V(s_t); last_value = V(s_T), the value of the state after the last step (a float).
  * dones[t] = 1.0 if the episode ended at step t: s_{t+1} is then the first state of a NEW episode,
    so nothing may be bootstrapped across that boundary.
  * delta_t = r_t + gamma * V(s_{t+1}) * (1 - done_t) - V(s_t), where V(s_{t+1}) = values[t + 1] for
    t < T - 1 and last_value for t = T - 1.
  * A_t = delta_t + gamma * lam * (1 - done_t) * A_{t+1}, computed backwards from t = T - 1 (A_T = 0).
  * returns = A + values: the targets for the value function, always from the RAW advantages.
  * If normalize, the returned advantages are standardised: (A - mean) / (std + 1e-8)
    (torch.std, unbiased). The returns are not affected by this option.

Returns (advantages, returns), both (T,).

Observed in a PPO run: switching on advantage normalisation makes the value function much WORSE (its
loss plateaus high and its explained variance stays near zero); the first step of every rollout gets
an advantage of exactly 0; and the value estimates for the last step of each episode are pulled towards
the value of the NEXT episode's first state, as if the episode had not ended. There are exactly 3 bugs.

What the tests check
--------------------
  * Agreement with a brute-force reference (the explicit discounted sum of deltas up to the episode end).
  * Special cases: T = 1, lam = 0 (A = delta), lam = 1 (discounted return minus value).
  * No bootstrapping across dones: the value of the next episode's first state cannot affect the
    previous episode's advantages.
  * returns == raw advantages + values, whether or not the advantages are normalised.
"""

from __future__ import annotations

import torch


def compute_gae(
    rewards: torch.Tensor,
    values: torch.Tensor,
    dones: torch.Tensor,
    last_value: float,
    gamma: float = 0.99,
    lam: float = 0.95,
    normalize: bool = False,
) -> tuple[torch.Tensor, torch.Tensor]:
    T = rewards.shape[0]
    advantages = torch.zeros_like(rewards)
    gae = 0.0
    for t in range(T - 1, 0, -1):
        next_value = last_value if t == T - 1 else values[t + 1]
        not_done = 1.0 - dones[t]
        delta = rewards[t] + gamma * next_value - values[t]
        gae = delta + gamma * lam * not_done * gae
        advantages[t] = gae
    if normalize:
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
    returns = advantages + values
    return advantages, returns
