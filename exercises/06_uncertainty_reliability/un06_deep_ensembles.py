"""un06 · Deep Ensembles with Heteroscedastic Gaussian Heads  (medium · 35 min)

Skills: two-headed nn.Module, Gaussian NLL, training loop (PyTorch)     Similar: Lakshminarayanan et al. 2017
Why it matters: deep ensembles are the baseline every uncertainty method is compared against,
and "separate aleatoric from epistemic in regression" is a standard whiteboard question. The
live-coding version checks a clean module, a correct NLL, a tidy training loop, and the mixture
moments, which is exactly what robustness and model-evaluation teams do day to day.

Problem
-------
PyTorch. 1-D (or low-dimensional) regression, x (N, in_dim), y (N, 1).

  * class GaussianMLP(nn.Module), GaussianMLP(in_dim=1, hidden=64)
        Layers: Linear(in_dim, hidden) -> ReLU -> Linear(hidden, hidden) -> ReLU -> Linear(hidden, 2).
        forward(x) -> (mu, log_var), each (N, 1): column 0 of the last layer is the mean, column 1
        the log-variance, clamped to [-10, 10] for numerical safety.
  * gaussian_nll(mu, log_var, y) -> scalar tensor
        mean over the batch of 0.5 * (log_var + (y - mu)^2 / exp(log_var)): the Gaussian negative
        log-likelihood without the constant 0.5 log(2 pi). This is exactly
        F.gaussian_nll_loss(mu, y, log_var.exp(), full=False, reduction="mean") (the tests check it;
        do not call it).
  * train_ensemble(x, y, n_members=5, steps=300, lr=1e-2, seed=0) -> list[GaussianMLP]
        For member k: torch.manual_seed(seed + k), build a GaussianMLP(x.shape[1]), train it with
        full-batch Adam(lr) on gaussian_nll for `steps` steps. Different initialisations are the only
        source of diversity here (no bootstrap).
  * ensemble_predict(models, x) -> (mean, aleatoric, epistemic, total), each (N, 1), no grad
        Treat the ensemble as a uniform mixture of the M Gaussians N(mu_m, var_m):
            mean      = (1/M) sum_m mu_m
            aleatoric = (1/M) sum_m var_m                     average predicted noise
            epistemic = (1/M) sum_m (mu_m - mean)^2           spread of the means (divide by M, not M-1)
            total     = aleatoric + epistemic                 = variance of the mixture

Examples
--------
    two members with (mu, var) = (0, 1) and (2, 3) at some x:
        mean 1.0, aleatoric 2.0, epistemic 1.0, total 3.0
    Trained on x in [-1, 1]: epistemic is tiny inside [-1, 1] and much larger at x = 3.

Shapes
------
    x (N, in_dim) -> mu, log_var (N, 1);  M members stacked -> (M, N, 1) -> reduce over axis 0

Aim for
-------
Say "law of total variance" when you write the combination, and say why the population
variance (1/M) is the right one here.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class GaussianMLP(nn.Module):
    def __init__(self, in_dim: int = 1, hidden: int = 64):
        super().__init__()
        # TODO: self.net = Linear(in_dim, hidden) -> ReLU -> Linear(hidden, hidden) -> ReLU -> Linear(hidden, 2)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError


def gaussian_nll(mu: torch.Tensor, log_var: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def train_ensemble(
    x: torch.Tensor, y: torch.Tensor, n_members: int = 5, steps: int = 300, lr: float = 1e-2, seed: int = 0
) -> list[GaussianMLP]:
    # TODO: your code here
    raise NotImplementedError


def ensemble_predict(
    models: list[nn.Module], x: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
