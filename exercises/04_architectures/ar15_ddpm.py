"""ar15 · DDPM: Noise Schedule, Training Loss, Sampling Step  (hard · 40 min)

Skills: closed-form forward process, per-sample broadcasting, posterior mean    Similar: Ho et al. (2020)
Why it matters: diffusion models are the standard generative model for images, video, actions
(diffusion policies) and increasingly world models. Interviewers ask for the forward process, the
epsilon-prediction loss and one reverse step, then check your indexing at t = 0 and your broadcasting.

Problem
-------
Timesteps are 0-indexed in code: t = 0, ..., T-1 (code t corresponds to step t+1 in the paper).

1. `linear_beta_schedule(T, beta_start=1e-4, beta_end=0.02) -> (T,)`: betas evenly spaced from
   beta_start to beta_end inclusive (float32).

2. `DDPM(T=1000, beta_start=1e-4, beta_end=0.02)` (a plain class, not an nn.Module) with (T,) float32
   tensor attributes:
     * `betas`;  `alphas` = 1 - betas;  `alpha_bars[t]` = prod_{s <= t} alphas[s];
     * `alpha_bars_prev[t]` = alpha_bars[t-1], with alpha_bars_prev[0] = 1;
     * `posterior_variance[t]` = beta_tilde_t = (1 - alpha_bars_prev[t]) / (1 - alpha_bars[t]) * betas[t]
       (it is 0 at t = 0).
   and the integer `self.T`. Methods (t is always an int64 tensor of shape (B,), one step per sample;
   x tensors have shape (B, ...) with any number of trailing dims):
     * `q_sample(x0, t, noise=None) -> x_t = sqrt(alpha_bar_t) * x0 + sqrt(1 - alpha_bar_t) * noise`,
       drawing noise ~ N(0, I) when it is None.
     * `training_loss(model, x0, t=None, noise=None) -> scalar`: the "simple" DDPM loss
       mean( (model(x_t, t) - noise)^2 ) over all elements, with x_t = q_sample(x0, t, noise).
       When t is None draw it uniformly from {0, ..., T-1} (one per sample); when noise is None draw it.
       `model(x_t, t)` predicts the noise and returns a tensor shaped like x_t.
     * `p_mean_variance(model, x_t, t) -> (mean, variance)`: the reverse-step Gaussian, with
           mean = (x_t - betas_t / sqrt(1 - alpha_bar_t) * model(x_t, t)) / sqrt(alphas_t)
           variance = posterior_variance_t, shaped so that it broadcasts against x_t.
     * `p_sample(model, x_t, t, noise=None) -> x_{t-1} = mean + sqrt(variance) * noise`, with NO noise
       added for samples whose t == 0 (their output is exactly the mean).
     * `sample(model, shape) -> x_0`: start from x_{T-1} ~ N(0, I) of the given shape and apply
       p_sample for t = T-1, T-2, ..., 0. No gradients.

A helper `extract(a, t, ndim)` is given: it picks a[t] for every sample and reshapes to (B, 1, ..., 1).

Examples
--------
    ddpm = DDPM(T=1000)
    ddpm.betas[0], ddpm.betas[-1]      -> 1e-4, 0.02
    ddpm.alpha_bars[-1]                -> ~4e-5   (x_T is almost pure noise)
    ddpm.posterior_variance[0]         -> 0.0
    x_t = ddpm.q_sample(x0, t=torch.tensor([0, 999]), noise=eps)   # sample 0 barely noised, sample 1 ~ eps

Shapes
------
    schedule tensors (T,);  t (B,) int64;  extract(a, t, x.ndim) -> (B, 1, ..., 1)
    x0, noise, x_t, model(x_t, t), mean (B, ...);  variance (B, 1, ..., 1);  loss ()

Aim for
-------
No Python loop over the batch. Say which formula you use for the posterior mean and why it equals the
true posterior mean when the model predicts the noise exactly.
"""

from __future__ import annotations

from typing import Callable

import torch
import torch.nn.functional as F


Denoiser = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]  # model(x_t, t) -> predicted noise


def extract(a: torch.Tensor, t: torch.Tensor, ndim: int) -> torch.Tensor:
    """a: (T,), t: (B,) int64 -> a[t] reshaped to (B, 1, ..., 1) with `ndim` dims. Given."""
    return a[t].reshape(-1, *([1] * (ndim - 1)))


def linear_beta_schedule(T: int, beta_start: float = 1e-4, beta_end: float = 0.02) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


class DDPM:
    def __init__(self, T: int = 1000, beta_start: float = 1e-4, beta_end: float = 0.02):
        # TODO: set self.T and the (T,) float32 tensors
        #   self.betas, self.alphas, self.alpha_bars, self.alpha_bars_prev, self.posterior_variance
        raise NotImplementedError

    def q_sample(self, x0: torch.Tensor, t: torch.Tensor, noise: torch.Tensor | None = None) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def training_loss(
        self, model: Denoiser, x0: torch.Tensor, t: torch.Tensor | None = None, noise: torch.Tensor | None = None
    ) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def p_mean_variance(
        self, model: Denoiser, x_t: torch.Tensor, t: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError

    def p_sample(
        self, model: Denoiser, x_t: torch.Tensor, t: torch.Tensor, noise: torch.Tensor | None = None
    ) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def sample(self, model: Denoiser, shape: tuple[int, ...]) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
