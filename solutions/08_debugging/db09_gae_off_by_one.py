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

# >>> HIDE
HINTS = [
    "Try T = 1 by hand: A_0 = r_0 + gamma * last_value * (1 - done_0) - V_0. Does the function return it? "
    "Then print which values of t the loop actually visits.",
    "Where does (1 - done_t) appear in the definition? Twice: in delta_t (no bootstrap value across the "
    "boundary) and in the recursion (no advantage carried across it). Count the occurrences in the code.",
    "Returns are value TARGETS: they must be in the units of V, i.e. computed from the raw advantages. "
    "What happens to them if the advantages are normalised first?",
]
# <<< HIDE


def compute_gae(
    rewards: torch.Tensor,
    values: torch.Tensor,
    dones: torch.Tensor,
    last_value: float,
    gamma: float = 0.99,
    lam: float = 0.95,
    normalize: bool = False,
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    T = rewards.shape[0]
    advantages = torch.zeros_like(rewards)
    gae = 0.0
    for t in reversed(range(T)):  # T-1, T-2, ..., 0: every step, including t = 0
        next_value = last_value if t == T - 1 else values[t + 1]
        not_done = 1.0 - dones[t]
        # No bootstrap across an episode end: s_{t+1} belongs to another episode.
        delta = rewards[t] + gamma * next_value * not_done - values[t]
        gae = delta + gamma * lam * not_done * gae
        advantages[t] = gae
    returns = advantages + values  # value targets from the RAW advantages
    if normalize:
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
    return advantages, returns
    # === STUB
    # T = rewards.shape[0]
    # advantages = torch.zeros_like(rewards)
    # gae = 0.0
    # for t in range(T - 1, 0, -1):
    #     next_value = last_value if t == T - 1 else values[t + 1]
    #     not_done = 1.0 - dones[t]
    #     delta = rewards[t] + gamma * next_value - values[t]
    #     gae = delta + gamma * lam * not_done * gae
    #     advantages[t] = gae
    # if normalize:
    #     advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
    # returns = advantages + values
    # return advantages, returns
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. range(T - 1, 0, -1) stops BEFORE 0: the first step of every rollout keeps advantage 0 (and return
#    V(s_0), so the value function is trained towards itself there). Symptom: "A_0 is exactly 0".
#    Find it: T = 1 returns zeros; print the visited indices. Fix: reversed(range(T)), or
#    range(T - 1, -1, -1). Python's half-open ranges make descending loops a classic off-by-one.
# 2. delta_t without (1 - done_t): at an episode end, gamma * V(first state of the NEXT episode) is
#    added to the terminal reward. The recursion is masked, so the leak is exactly one step deep, which
#    makes it easy to miss. Symptom: terminal (and hence all late-episode) values biased towards the
#    value of the next episode's start. Find it: change values[k + 1] where dones[k] = 1 and check that
#    A_k does not move. Fix: multiply the bootstrap term by (1 - done_t).
#    (Truncation by a time limit is different: there you SHOULD bootstrap with V(s_{t+1}) of the
#    truncated state; Gymnasium separates `terminated` from `truncated` for this reason.)
# 3. Normalising before computing the returns: returns = normalised A + V is no longer in reward units,
#    so the value function regresses to nonsense targets, and normalisation, which should only rescale
#    the policy gradient, "makes the value function worse". Find it: the returns must not depend on
#    the normalize flag; compare both calls. Fix: returns = A + V first, then normalise the copy used
#    by the policy loss.
#
# Method
# * Brute-force reference: A_t = sum_{l >= 0} (gamma lam)^l delta_{t+l}, stopped after the first done.
#   O(T^2), obviously correct, perfect for a test.
# * Limits: lam = 0 gives the TD error, lam = 1 gives the discounted (bootstrapped) return minus V.
# * Invariance: values of states the definition does not use must not affect the output.
#
# Follow-ups
# * Bias-variance: lam -> 0 relies on V (low variance, biased if V is wrong); lam -> 1 is Monte Carlo
#   (unbiased, high variance). Typical PPO: gamma = 0.99, lam = 0.95.
# * Vectorised over N environments: same loop over t with (N,) tensors; dones differ per environment.
# * Why return A + V and not the discounted return? It is the TD(lambda) return: the value target
#   consistent with the advantages the policy uses.
# Related: db04 (off-by-one in data windows), db08 (planning with a model).
# <<< HIDE
