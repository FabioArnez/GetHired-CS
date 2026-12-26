"""rl04 · REINFORCE with a Baseline  (medium · 25 min)

Skills: score-function surrogate loss, stop-gradient, variance reduction       Similar: Williams 1992; A2C, PPO
Why it matters: "write the policy-gradient loss" is the standard RL coding question. The two things
it tests are the sign (we MINIMIZE a loss, so it is minus the objective) and the stop-gradient on
the baseline; forgetting the latter makes the policy loss train the critic in the wrong direction.

Problem
-------
1. `reinforce_loss(log_probs, returns, baseline=None, normalize=False) -> scalar tensor`
       adv  = returns - baseline          (baseline = 0 if None; it must NOT receive gradient)
       if normalize: adv = (adv - adv.mean()) / (adv.std() + 1e-8)    (torch's default std)
       loss = -mean(adv * log_probs)
   `log_probs` (B,) carries the graph of the policy; `returns` (B,) are data; `baseline` (B,) may be
   the output of a learnable value function (so it may require grad) and is treated as a constant.

2. `train_bandit(bandit, steps=200, batch_size=64, lr=0.1, seed=0) -> logits (C, A)`
   Learn a softmax policy for the given `ContextualBandit`: one row of logits per context (a
   learnable (C, A) tensor, zeros at the start) and a learnable per-context baseline b (C,).
   Each step: draw `contexts = bandit.sample_contexts(batch_size)`, sample arms from
   Categorical(logits=logits[contexts]), get `rewards = bandit.pull(contexts, arms)`, and minimize
       reinforce_loss(log pi(arm | context), rewards, b[contexts]) + mean((b[contexts] - rewards)^2)
   with Adam(lr) over both tensors. Call torch.manual_seed(seed) first. Return the detached logits.

`ContextualBandit` (given) has C contexts and A arms; arm a in context c pays a noisy reward with
mean `bandit.means[c, a]`; `bandit.best_arm` (C,) is the argmax per context.

Examples
--------
    reinforce_loss(torch.tensor([-1., -2.]), torch.tensor([1., 3.]))              ->  3.5
    reinforce_loss(torch.tensor([-1., -2.]), torch.tensor([1., 3.]), torch.tensor([1., 1.]))  ->  2.0
    train_bandit(ContextualBandit())  ->  logits whose argmax per row equals bandit.best_arm

Shapes
------
    log_probs, returns, baseline: (B,)      logits: (C, A)      contexts, arms: (B,) int64

Aim for
-------
A loss whose gradient is the REINFORCE estimator: grad = -mean(adv * grad log pi). Vectorized over
the batch; no Python loop inside a step.
"""

from __future__ import annotations

import torch


class ContextualBandit:
    """C contexts x A arms; reward = means[c, a] + noise_std * N(0, 1). Uses the global torch RNG."""

    def __init__(self, n_contexts: int = 4, n_arms: int = 3, noise_std: float = 0.5, seed: int = 0):
        g = torch.Generator().manual_seed(seed)
        self.n_contexts, self.n_arms, self.noise_std = n_contexts, n_arms, noise_std
        self.means = torch.rand(n_contexts, n_arms, generator=g) * 0.5  # distractor arms in [0, 0.5)
        self.best_arm = torch.randint(n_arms, (n_contexts,), generator=g)
        self.means[torch.arange(n_contexts), self.best_arm] = 1.0  # the best arm pays 1 on average

    def sample_contexts(self, batch_size: int) -> torch.Tensor:
        return torch.randint(self.n_contexts, (batch_size,))

    def pull(self, contexts: torch.Tensor, arms: torch.Tensor) -> torch.Tensor:
        return self.means[contexts, arms] + self.noise_std * torch.randn(contexts.shape[0])


def reinforce_loss(
    log_probs: torch.Tensor,
    returns: torch.Tensor,
    baseline: torch.Tensor | None = None,
    normalize: bool = False,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def train_bandit(
    bandit: ContextualBandit, steps: int = 200, batch_size: int = 64, lr: float = 0.1, seed: int = 0
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
