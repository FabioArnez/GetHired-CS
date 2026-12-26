"""rl05 · PPO Clipped Objective  (medium · 25 min)

Skills: log-space importance ratios, clipping as a trust region, diagnostics     Similar: PPO (Schulman et al., 2017)
Why it matters: PPO is the default on-policy algorithm in robotics (locomotion, sim-to-real) and in
RLHF. Being able to write its loss, say which samples get zero gradient and why, and read the
diagnostics (clip fraction, approximate KL) is expected of anyone who claims RL experience.

Problem
-------
Implement `ppo_loss(new_logp, old_logp, advantages, values, returns, entropy,
clip_eps=0.2, vf_coef=0.5, ent_coef=0.01) -> dict` for a minibatch of B samples:

    ratio   = exp(new_logp - old_logp)                    pi_new(a|s) / pi_old(a|s)
    policy  = -mean( min(ratio * A, clip(ratio, 1 - eps, 1 + eps) * A) )
    value   = 0.5 * mean( (values - returns)^2 )
    entropy = mean(entropy)
    total   = policy + vf_coef * value - ent_coef * entropy

plus two diagnostics, both detached (no gradient):

    clip_fraction = mean( |ratio - 1| > clip_eps )         (as a float fraction)
    approx_kl     = mean( (ratio - 1) - log(ratio) )        (the low-variance "k3" KL estimator)

Return a dict with keys "total", "policy", "value", "entropy", "clip_fraction", "approx_kl", each a
0-dim tensor. `new_logp`, `values` and `entropy` come from the current networks and carry gradients;
`old_logp`, `advantages` and `returns` were computed at rollout time and must be treated as constants
(no gradient may reach them, even if the caller forgot to detach them).

Examples
--------
    new_logp = old_logp = 0, advantages = [1, -1], values = returns, entropy = 0
        -> policy = 0 (= -mean(A)), value = 0, clip_fraction = 0, approx_kl = 0
    one sample with A = +2 and ratio = 1.5 (clip_eps = 0.2)
        -> policy = -min(1.5 * 2, 1.2 * 2) = -2.4, and d policy / d new_logp = 0

Shapes
------
    every input: (B,)            every output: 0-dim tensor

Aim for
-------
Compute the ratio in log space (exp of a difference, never a division of probabilities). Be ready to
explain on which side of the clip the gradient vanishes for A > 0 and for A < 0.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Detach the rollout-time tensors first: old_logp, advantages, returns = (t.detach() for t in ...). "
    "Then log_ratio = new_logp - old_logp and ratio = log_ratio.exp().",
    "Two surrogates: surr1 = ratio * A and surr2 = ratio.clamp(1 - eps, 1 + eps) * A; the policy loss is "
    "-torch.min(surr1, surr2).mean(). The min makes it a pessimistic (lower) bound on the improvement.",
    "Diagnostics under torch.no_grad(): clip_fraction = ((ratio - 1).abs() > eps).float().mean(); "
    "approx_kl = ((ratio - 1) - log_ratio).mean().",
]
# <<< HIDE


def ppo_loss(
    new_logp: torch.Tensor,
    old_logp: torch.Tensor,
    advantages: torch.Tensor,
    values: torch.Tensor,
    returns: torch.Tensor,
    entropy: torch.Tensor,
    clip_eps: float = 0.2,
    vf_coef: float = 0.5,
    ent_coef: float = 0.01,
) -> dict[str, torch.Tensor]:
    # >>> SOLUTION
    old_logp, advantages, returns = old_logp.detach(), advantages.detach(), returns.detach()
    log_ratio = new_logp - old_logp
    ratio = log_ratio.exp()  # log space: stable even when both probabilities are tiny

    surr1 = ratio * advantages
    surr2 = ratio.clamp(1.0 - clip_eps, 1.0 + clip_eps) * advantages
    policy = -torch.min(surr1, surr2).mean()  # pessimistic bound; min picks the clipped term only
    # when clipping REMOVES an incentive, so the gradient is zero exactly there

    value = 0.5 * ((values - returns) ** 2).mean()
    ent = entropy.mean()
    total = policy + vf_coef * value - ent_coef * ent  # minus: we maximize entropy

    with torch.no_grad():
        clip_fraction = ((ratio - 1.0).abs() > clip_eps).float().mean()
        approx_kl = ((ratio - 1.0) - log_ratio).mean()  # >= 0 sample-wise, unbiased for KL(old || new)
    return {
        "total": total,
        "policy": policy,
        "value": value,
        "entropy": ent,
        "clip_fraction": clip_fraction,
        "approx_kl": approx_kl,
    }
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Where the gradient is zero (the interview question): with r = ratio,
#     A > 0: the objective is min(r, 1 + eps) * A -> flat (zero gradient) once r > 1 + eps: no further
#            push to make a good action even more likely than the trust region allows.
#     A < 0: the objective is max(r, 1 - eps) * A -> flat once r < 1 - eps.
#   On the other side (A > 0 with r < 1 - eps, or A < 0 with r > 1 + eps) the unclipped term is the
#   min, so the gradient is still there: PPO always lets you UNDO a bad move.
# * clip_fraction counts |r - 1| > eps on both sides, which is the logged diagnostic in CleanRL / SB3;
#   the zero-gradient set is only the "relevant side" described above. Healthy runs: clip fraction
#   ~0.05-0.2 and approx_kl ~0.01-0.02; many implementations stop the epoch early when approx_kl
#   exceeds a target (e.g. 0.015).
# * k3 estimator: with r = p_new / p_old and samples from p_old, (r - 1) - log r is >= 0 for every
#   sample and its mean is an unbiased estimate of KL(p_old || p_new) (Schulman's blog "Approximating
#   KL divergence"); -mean(log r) is unbiased but can go negative.
# * PPO in one paragraph: collect a rollout with pi_old, compute GAE advantages (rl01), normalize them
#   per minibatch, then run K epochs of minibatch SGD on this loss. The clip replaces TRPO's KL
#   constraint with a first-order, cheap surrogate. Common extras: value clipping (the new value
#   may not move more than eps from the old one), global gradient-norm clipping at 0.5, learning-rate
#   annealing, orthogonal init, observation normalization.
# * Pitfalls: forgetting to detach old_logp (gradient flows into the old policy's graph); computing
#   probabilities and dividing (underflow); using max instead of min; a wrong sign on the entropy
#   bonus; normalizing advantages over the whole batch but training on minibatches (fine) vs normalizing
#   returns (not the same thing).
# * Follow-ups: "Why is PPO on-policy if it reuses data for K epochs?" -> the ratio corrects for the
#   small policy change, and the clip keeps it small; data older than one iteration is discarded.
#   "PPO vs SAC for robot learning?" -> PPO: massively parallel sims (Isaac Gym), stable;
#   SAC: sample efficient, off-policy, better on real hardware budgets (rl07).
# <<< HIDE
