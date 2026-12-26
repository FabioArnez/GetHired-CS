"""un14 · Regression Calibration: PIT, Quantile ECE and ENCE  (medium · 25 min)

Skills: PIT with torch.special, sort + searchsorted, equal-mass bins (PyTorch)     Similar: Kuleshov et al. 2018; Levi et al. 2019
Why it matters: un01 checks a classifier's confidence; this checks a regressor's error bars,
which is what world models, dynamics ensembles and perception heads actually output. The
interview content is the two definitions of "calibrated" for regression (quantile vs variance)
and why neither implies the other: a model whose sigma carries no information about its own
error can still look perfectly calibrated under the first.

Problem
-------
PyTorch. A regressor predicts a Gaussian N(mu_i, sigma_i^2) for each target y_i. All inputs
are 1-D float tensors of shape (n,), with sigma > 0.

Implement

  * pit(mu, sigma, y) -> (n,)
        The probability integral transform u_i = Phi((y_i - mu_i) / sigma_i): the predicted CDF
        evaluated at the observed target. If every predictive distribution is right, u ~ Uniform(0, 1).
  * quantile_calibration(mu, sigma, y, n_levels=19) -> (levels, observed, ece)
        levels: p_j = j / (n_levels + 1) for j = 1..n_levels  (19 -> 0.05, 0.10, ..., 0.95).
        observed_j: fraction of samples with u_i <= p_j, i.e. how often y fell below the
        predicted p_j-quantile. Calibrated: observed_j = p_j.
        ece = mean_j |observed_j - p_j|, a Python float (the "mean absolute calibration error").
        levels and observed are (n_levels,) tensors.
  * ence(mu, sigma, y, n_bins=10) -> (rmv, rmse, ence)
        Expected normalised calibration error, a variance-based check. Sort the samples by sigma,
        ascending, with a stable sort, and split the sorted indices into n_bins contiguous groups
        with torch.tensor_split (equal-mass bins; sizes differ by at most one, larger groups first).
        For each bin b:
            RMV_b  = sqrt(mean_{i in b} sigma_i^2)           root mean predicted variance
            RMSE_b = sqrt(mean_{i in b} (y_i - mu_i)^2)      root mean squared error
        ence = (1 / n_bins) * sum_b |RMV_b - RMSE_b| / RMV_b, a Python float.
        rmv and rmse are (n_bins,) tensors. You may assume n >= n_bins.

Examples
--------
    mu = [0., 1., 2., 3.],  sigma = [1., 2., 1., 0.5],  y = [-1., 1.4, 2.5, 4.]     (z = [-1, 0.2, 0.5, 2])
    pit(mu, sigma, y)                              -> [0.1587, 0.5793, 0.6915, 0.9772]
    quantile_calibration(mu, sigma, y, n_levels=3) -> levels [0.25, 0.5, 0.75],
                                                      observed [0.25, 0.25, 0.75], ece 0.0833

    mu = [0., 0., 0., 0.],  sigma = [3., 1., 3., 1.],  y = [3., -2., -3., 2.]
    ence(mu, sigma, y, n_bins=2)                   -> rmv [1., 3.], rmse [2., 3.], ence 0.5
                                                      (|1 - 2| / 1 + |3 - 3| / 3) / 2

Shapes
------
    mu, sigma, y (n,)  ->  u (n,);  levels, observed (n_levels,);  rmv, rmse (n_bins,)

Aim for
-------
No Python loop over samples. Count with one sort and torch.searchsorted (O((n + M) log n))
or with a broadcast comparison (O(n M) memory); a loop over the n_bins groups is fine.
"""

from __future__ import annotations

import torch


def pit(mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def quantile_calibration(
    mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor, n_levels: int = 19
) -> tuple[torch.Tensor, torch.Tensor, float]:
    # TODO: your code here
    raise NotImplementedError


def ence(
    mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor, n_bins: int = 10
) -> tuple[torch.Tensor, torch.Tensor, float]:
    # TODO: your code here
    raise NotImplementedError
