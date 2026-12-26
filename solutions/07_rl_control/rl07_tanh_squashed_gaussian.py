"""rl07 · Tanh-Squashed Gaussian Policy  (medium · 25 min)

Skills: reparameterisation, change of variables, stable log-Jacobians     Similar: SAC (Haarnoja et al., 2018)
Why it matters: SAC is the standard off-policy algorithm for continuous control (manipulation, real
robots, drones). Its actor samples a Gaussian, squashes it with tanh and must correct the density
for the squash; getting the Jacobian term wrong (or unstable) silently breaks the entropy bonus.
Interviewers ask you to derive and implement this term.

Problem
-------
Implement, with PyTorch:

1. `tanh_log_det_jacobian(u) -> tensor` shaped like u: the elementwise log |d tanh(u) / du|
       log(1 - tanh(u)^2) = 2 * (log 2 - u - softplus(-2u))
   using the right-hand form, which stays finite for large |u| (the left one gives log(0) = -inf).

2. `sample_action(mu, log_std, low=None, high=None, deterministic=False, generator=None)
       -> (action, log_prob)`
   for a diagonal Gaussian with mean `mu` and log standard deviation `log_std` (both (B, A)):
     * draw eps = torch.randn(mu.shape, generator=generator, dtype=mu.dtype) and set
       u = mu + exp(log_std) * eps (reparameterised: gradients flow to mu and log_std);
       if deterministic, u = mu (the evaluation-time action);
     * a = tanh(u), in (-1, 1);
     * log_prob = sum over action dims of [ log N(u; mu, std) - log(1 - tanh(u)^2) ]   -> (B,)
     * if `low` and `high` are given (tensors or floats, broadcastable to (A,)), rescale
       action = low + (a + 1) * (high - low) / 2 and subtract sum log((high - low) / 2) from log_prob
       (another change of variables, with a constant Jacobian).
   Return (action (B, A), log_prob (B,)).

Examples
--------
    tanh_log_det_jacobian(torch.tensor([0.0, 50.0]))  ->  [0.0, 2*log 2 - 100 = -98.61]   (naive: -inf)
    sample_action(torch.zeros(1, 1), torch.zeros(1, 1), deterministic=True)
        ->  action [[0.]], log_prob [log N(0; 0, 1)] = [-0.9189]

Shapes
------
    mu, log_std, eps, u, action: (B, A)      log_prob: (B,)      low, high: (A,) or scalars

Aim for
-------
No Python loops; no call to torch.atanh (you already have u, never invert the tanh).
"""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "Change of variables: if a = f(u) with f invertible, log p_a(a) = log p_u(u) - log |f'(u)|. For "
    "independent dimensions the Jacobian is diagonal, so the log-det is a sum over dimensions.",
    "1 - tanh(u)^2 = 4 / (e^u + e^-u)^2, so log(1 - tanh^2 u) = 2 * (log 2 - log(e^u + e^-u)) "
    "= 2 * (log 2 - u - log(1 + e^(-2u))) = 2 * (log 2 - u - F.softplus(-2u)).",
    "Gaussian log-density per dimension: -0.5 * eps^2 - log_std - 0.5 * log(2 pi) with eps = (u - mu) / std "
    "(or torch.distributions.Normal(mu, std).log_prob(u)). Sum over dim -1 AFTER subtracting the "
    "tanh term. For the rescale, log_prob -= torch.log((high - low) / 2) summed over the A dimensions.",
]
# <<< HIDE


def tanh_log_det_jacobian(u: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # log(1 - tanh^2 u) rewritten so that nothing underflows to log(0) for large |u|
    return 2.0 * (math.log(2.0) - u - F.softplus(-2.0 * u))
    # <<< SOLUTION


def sample_action(
    mu: torch.Tensor,
    log_std: torch.Tensor,
    low=None,
    high=None,
    deterministic: bool = False,
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    std = log_std.exp()
    if deterministic:
        eps = torch.zeros_like(mu)
    else:
        eps = torch.randn(mu.shape, generator=generator, dtype=mu.dtype)
    u = mu + std * eps  # reparameterisation: u is a differentiable function of (mu, log_std)

    # Gaussian log-density of u, written with eps to avoid recomputing (u - mu) / std
    log_normal = -0.5 * eps**2 - log_std - 0.5 * math.log(2.0 * math.pi)
    log_prob = (log_normal - tanh_log_det_jacobian(u)).sum(dim=-1)
    action = torch.tanh(u)

    if low is not None and high is not None:
        low = torch.as_tensor(low, dtype=mu.dtype)
        high = torch.as_tensor(high, dtype=mu.dtype)
        half_range = (high - low) / 2.0
        action = low + (action + 1.0) * half_range
        # constant Jacobian of the affine map; broadcast so that scalars count once per dimension
        log_prob = log_prob - torch.log(half_range).expand(mu.shape[-1]).sum()
    return action, log_prob
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Derivation of the stable form: 1 - tanh^2 u = sech^2 u = 4 / (e^u + e^-u)^2. Taking logs,
#   2 log 2 - 2 log(e^u (1 + e^(-2u))) = 2 (log 2 - u - softplus(-2u)). For u -> +inf this is
#   ~ 2 log 2 - 2u, finite; the naive log(1 - tanh(u)^2) hits 1 - 1 = 0 around |u| > 9 in float32.
#   Many codebases instead write log(1 - a^2 + 1e-6): it works but biases the density.
# * Why squash at all: actuators have limits. Clipping a Gaussian sample would put probability mass
#   exactly on the bounds and kill the gradient there; tanh keeps a smooth, invertible map, so the
#   log-density (needed for SAC's entropy term) is exact.
# * SAC in one paragraph: off-policy actor-critic with a maximum-entropy objective
#   E[sum r + alpha * H(pi(.|s))]. Two Q-networks (take the min against overestimation, like TD3) with
#   Polyak-averaged targets; target y = r + gamma (1 - d) (min_j Q_targ_j(s', a') - alpha log pi(a'|s')),
#   a' ~ pi(.|s'). The actor minimises E[alpha log pi(a|s) - min_j Q_j(s, a)] with a = rsample, which is
#   why the reparameterisation matters: the gradient flows from Q through a into mu and log_std.
#   alpha is tuned automatically to keep the entropy near a target (typically -dim(A)).
# * Practical details: clamp log_std to e.g. [-20, 2] (or squash it with tanh into a range);
#   use deterministic=True (tanh(mu)) for evaluation; the entropy of the squashed distribution has
#   no closed form, so SAC uses the single-sample estimate -log pi(a|s).
# * Pitfalls: summing log_prob over the batch instead of the action dimension; forgetting the
#   Jacobian (the policy then collapses to the bounds, where the Gaussian density looks high);
#   computing u = atanh(a) from a clipped action (inf/NaN); using .sample() (no gradient).
# * Follow-ups: "Why not use torch.distributions?" TransformedDistribution(Normal, TanhTransform)
#   computes the same thing (the tests use it as reference); with cache_size=1 it avoids the atanh.
#   "Discrete SAC?" the expectation over actions is computed exactly instead of sampled.
# <<< HIDE
