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


def tanh_log_det_jacobian(u: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sample_action(
    mu: torch.Tensor,
    log_std: torch.Tensor,
    low=None,
    high=None,
    deterministic: bool = False,
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
