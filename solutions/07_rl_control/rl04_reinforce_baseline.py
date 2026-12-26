"""rl04 · REINFORCE with a Baseline  (medium · 25 min)

Skills: score-function surrogate loss, stop-gradient, variance reduction       Similar: Williams 1992; A2C, PPO
Why it matters: "write the policy-gradient loss" is the standard RL coding question. The two things
it tests are the sign (we MINIMISE a loss, so it is minus the objective) and the stop-gradient on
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
   Categorical(logits=logits[contexts]), get `rewards = bandit.pull(contexts, arms)`, and minimise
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
A loss whose gradient is the REINFORCE estimator: grad = -mean(adv * grad log pi). Vectorised over
the batch; no Python loop inside a step.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "The policy gradient is E[adv * grad log pi(a|s)]. A loss whose gradient is minus that is "
    "-(adv * log_probs).mean(), as long as adv is treated as a constant.",
    "baseline.detach() cuts the graph: the baseline is trained by its own MSE loss, never by the policy "
    "loss. Detach the returns as well for safety (they are data).",
    "train_bandit: logits = torch.zeros(C, A, requires_grad=True); b = torch.zeros(C, requires_grad=True); "
    "opt = torch.optim.Adam([logits, b], lr=lr). In the loop: dist = torch.distributions.Categorical("
    "logits=logits[ctx]); arms = dist.sample(); r = bandit.pull(ctx, arms); loss = reinforce_loss("
    "dist.log_prob(arms), r, b[ctx]) + ((b[ctx] - r) ** 2).mean().",
]
# <<< HIDE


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
    # >>> SOLUTION
    adv = returns.detach()
    if baseline is not None:
        adv = adv - baseline.detach()  # stop-gradient: the baseline is a constant for the policy loss
    if normalize:
        adv = (adv - adv.mean()) / (adv.std() + 1e-8)
    return -(adv * log_probs).mean()  # minus: optimisers minimise, we want to ascend J
    # <<< SOLUTION


def train_bandit(
    bandit: ContextualBandit, steps: int = 200, batch_size: int = 64, lr: float = 0.1, seed: int = 0
) -> torch.Tensor:
    # >>> SOLUTION
    torch.manual_seed(seed)
    logits = torch.zeros(bandit.n_contexts, bandit.n_arms, requires_grad=True)
    baseline = torch.zeros(bandit.n_contexts, requires_grad=True)
    opt = torch.optim.Adam([logits, baseline], lr=lr)
    for _ in range(steps):
        ctx = bandit.sample_contexts(batch_size)
        dist = torch.distributions.Categorical(logits=logits[ctx])
        arms = dist.sample()  # sampling is not differentiable; the gradient comes via log_prob
        rewards = bandit.pull(ctx, arms)
        b = baseline[ctx]
        loss = reinforce_loss(dist.log_prob(arms), rewards, b) + ((b - rewards) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return logits.detach()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The policy-gradient theorem in one line: grad J = E_{tau ~ pi}[ sum_t grad log pi(a_t|s_t) * A_t ],
#   using the identity grad p = p * grad log p (the "log-derivative trick"). The surrogate
#   -mean(adv * log_prob) is not a meaningful number by itself; only its gradient is.
# * Why a baseline does not add bias: E_a[b(s) grad log pi(a|s)] = b(s) * grad sum_a pi(a|s)
#   = b(s) * grad 1 = 0, for any b that does not depend on the action. It only changes the variance;
#   b(s) ~ V(s) is close to the variance-optimal choice. An ACTION-dependent baseline would bias it.
# * Why detach: without it, d(loss)/d(b) = +mean(log_probs) pushes b to wherever makes the policy
#   loss smaller, which has nothing to do with predicting returns. The critic has its own MSE loss.
# * Advantage normalisation (per batch) rescales the step size and centres adv; it is standard in
#   PPO implementations, slightly biased, and it cannot be used with batch size 1 (std undefined).
# * Pitfalls: sign error (the policy gets worse); summing over time without discounting correctly
#   (use reward-to-go, rl01); log_probs from a different distribution than the sampled actions;
#   calling .sample() and expecting gradients (use log_prob; rsample is for reparameterisable,
#   continuous actions, see rl07).
# * Follow-ups: "Variance is still high, what next?" -> learned critic + GAE (rl01), PPO's clipped
#   ratio for multiple epochs per batch (rl05), entropy bonus to avoid premature collapse.
# <<< HIDE
