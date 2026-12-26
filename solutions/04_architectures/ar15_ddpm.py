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

# >>> HIDE
HINTS = [
    "Schedule: alpha_bars = torch.cumprod(alphas, 0) (compute it in float64 and cast back if you like); "
    "alpha_bars_prev = torch.cat([torch.ones(1), alpha_bars[:-1]]).",
    "Every per-timestep coefficient must broadcast against x of shape (B, ...): use "
    "extract(self.alpha_bars, t, x0.ndim), which is (B, 1, ..., 1).",
    "training_loss: t = torch.randint(0, self.T, (B,)) and noise = torch.randn_like(x0) when missing; "
    "x_t = self.q_sample(x0, t, noise); return F.mse_loss(model(x_t, t), noise).",
    "p_sample: mean, var = self.p_mean_variance(...); mask = (t > 0) reshaped to (B, 1, ..., 1); "
    "return mean + mask * var.sqrt() * noise. sample: x = randn(shape), then loop "
    "for i in reversed(range(T)) with t = torch.full((B,), i, dtype=torch.long).",
]
# <<< HIDE


Denoiser = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]  # model(x_t, t) -> predicted noise


def extract(a: torch.Tensor, t: torch.Tensor, ndim: int) -> torch.Tensor:
    """a: (T,), t: (B,) int64 -> a[t] reshaped to (B, 1, ..., 1) with `ndim` dims. Given."""
    return a[t].reshape(-1, *([1] * (ndim - 1)))


def linear_beta_schedule(T: int, beta_start: float = 1e-4, beta_end: float = 0.02) -> torch.Tensor:
    # >>> SOLUTION
    return torch.linspace(beta_start, beta_end, T, dtype=torch.float32)
    # <<< SOLUTION


class DDPM:
    def __init__(self, T: int = 1000, beta_start: float = 1e-4, beta_end: float = 0.02):
        # >>> SOLUTION
        self.T = T
        self.betas = linear_beta_schedule(T, beta_start, beta_end)
        self.alphas = 1.0 - self.betas
        # cumulative product of up to 1000 factors: do it in float64, then cast back
        self.alpha_bars = torch.cumprod(self.alphas.double(), dim=0).float()
        self.alpha_bars_prev = torch.cat([torch.ones(1), self.alpha_bars[:-1]])  # alpha_bar_{t-1}, 1 at t = 0
        self.posterior_variance = self.betas * (1.0 - self.alpha_bars_prev) / (1.0 - self.alpha_bars)
        # === STUB
        # # TODO: set self.T and the (T,) float32 tensors
        # #   self.betas, self.alphas, self.alpha_bars, self.alpha_bars_prev, self.posterior_variance
        # raise NotImplementedError
        # <<< SOLUTION

    def q_sample(self, x0: torch.Tensor, t: torch.Tensor, noise: torch.Tensor | None = None) -> torch.Tensor:
        # >>> SOLUTION
        if noise is None:
            noise = torch.randn_like(x0)
        ab = extract(self.alpha_bars, t, x0.ndim)  # (B, 1, ..., 1)
        return ab.sqrt() * x0 + (1.0 - ab).sqrt() * noise  # q(x_t | x_0) in closed form
        # <<< SOLUTION

    def training_loss(
        self, model: Denoiser, x0: torch.Tensor, t: torch.Tensor | None = None, noise: torch.Tensor | None = None
    ) -> torch.Tensor:
        # >>> SOLUTION
        if t is None:
            t = torch.randint(0, self.T, (x0.shape[0],))  # uniform over {0, ..., T-1}
        if noise is None:
            noise = torch.randn_like(x0)
        x_t = self.q_sample(x0, t, noise)
        return F.mse_loss(model(x_t, t), noise)  # epsilon prediction
        # <<< SOLUTION

    def p_mean_variance(
        self, model: Denoiser, x_t: torch.Tensor, t: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        nd = x_t.ndim
        beta, alpha, ab = (extract(a, t, nd) for a in (self.betas, self.alphas, self.alpha_bars))
        eps = model(x_t, t)
        # posterior mean of q(x_{t-1} | x_t, x_0) with x_0 replaced by its estimate from eps
        mean = (x_t - beta / (1.0 - ab).sqrt() * eps) / alpha.sqrt()
        return mean, extract(self.posterior_variance, t, nd)
        # <<< SOLUTION

    def p_sample(
        self, model: Denoiser, x_t: torch.Tensor, t: torch.Tensor, noise: torch.Tensor | None = None
    ) -> torch.Tensor:
        # >>> SOLUTION
        mean, var = self.p_mean_variance(model, x_t, t)
        if noise is None:
            noise = torch.randn_like(x_t)
        keep = (t > 0).to(x_t.dtype).reshape(-1, *([1] * (x_t.ndim - 1)))  # no noise on the final step
        return mean + keep * var.sqrt() * noise
        # <<< SOLUTION

    def sample(self, model: Denoiser, shape: tuple[int, ...]) -> torch.Tensor:
        # >>> SOLUTION
        with torch.no_grad():
            x = torch.randn(shape)  # x_{T-1} ~ N(0, I)
            for i in reversed(range(self.T)):
                t = torch.full((shape[0],), i, dtype=torch.long)
                x = self.p_sample(model, x, t)
        return x
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why the posterior mean formula works: q(x_{t-1} | x_t, x_0) is Gaussian with
#       mean = sqrt(ab_{t-1}) beta_t / (1 - ab_t) * x_0 + sqrt(alpha_t) (1 - ab_{t-1}) / (1 - ab_t) * x_t
#   and variance beta_tilde_t. Substituting x_0 = (x_t - sqrt(1 - ab_t) eps) / sqrt(ab_t) gives
#       mean = (x_t - beta_t / sqrt(1 - ab_t) * eps) / sqrt(alpha_t).
#   So an exact noise predictor gives the exact posterior mean (the tests check this with an oracle).
# * Why MSE on eps: the ELBO of the diffusion model is a sum over t of KLs between Gaussians, each a
#   weighted squared error on eps. Ho et al. drop the weights ("L_simple"), which down-weights the easy
#   small-t terms and gives better samples. eps / sqrt(1 - ab_t) is (minus) the score, grad log q(x_t),
#   which links DDPM to score matching and SDEs.
# * Cost: training is one network call per example (random t); sampling needs T sequential calls. Hence
#   DDIM (deterministic, 20-50 steps), DPM-Solver, distillation and consistency models.
# * Variance choice: beta_tilde_t (used here) and beta_t are the two extremes that are optimal for a
#   deterministic x_0 and for x_0 ~ N(0, I); both give similar samples. Improved DDPM learns an
#   interpolation between them.
# * Pitfalls: off-by-one in t (sampling t from 1..T, or alpha_bars_prev not starting at 1); adding noise at
#   t = 0; shapes (B,) * (B, C, H, W) not broadcasting (extract to (B, 1, 1, 1)); computing the
#   cumulative product in low precision; mixing up alpha_t and alpha_bar_t in the mean (1 / sqrt(alpha_t)
#   out front, sqrt(1 - alpha_bar_t) under beta_t).
# * Follow-ups an interviewer may ask:
#   - Cosine schedule (Nichol & Dhariwal)? The linear schedule destroys information too fast at low
#     resolution (alpha_bar is already tiny for the last ~third of the steps); a cosine alpha_bar spends
#     more steps at useful noise levels.
#   - x0- or v-prediction? Same information, different weighting and conditioning; v = sqrt(ab) eps -
#     sqrt(1 - ab) x0 is common for video and distillation.
#   - Conditioning and classifier-free guidance? Train with the condition dropped 10% of the time; at
#     sampling use eps = (1 + w) eps(x, c) - w eps(x, none).
#   - Where do diffusion world models fit? DIAMOND, GameNGen and video models predict the next frame
#     with a conditional diffusion model; DiT-style blocks (ar16, AdaLN-Zero) inject t and actions.
# * Related: ar14 (VAE: diffusion is a hierarchical VAE with a fixed encoder), ar16 (AdaLN-Zero).
# <<< HIDE
