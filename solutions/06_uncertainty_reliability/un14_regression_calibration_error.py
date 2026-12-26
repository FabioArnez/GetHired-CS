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

# >>> HIDE
HINTS = [
    "pit is one line: torch.special.ndtr((y - mu) / sigma) (or torch.distributions.Normal(mu, sigma).cdf(y)).",
    "levels = torch.arange(1, n_levels + 1, dtype=u.dtype) / (n_levels + 1). observed_j counts PITs <= p_j: "
    "torch.searchsorted(torch.sort(u).values, levels, right=True) returns exactly those counts; divide by n.",
    "ence: groups = torch.tensor_split(torch.argsort(sigma, stable=True), n_bins). For each group g, "
    "sigma[g].pow(2).mean().sqrt() and (y[g] - mu[g]).pow(2).mean().sqrt(); torch.stack the lists.",
]
# <<< HIDE


def pit(mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return torch.special.ndtr((y - mu) / sigma)  # standard normal CDF of the standardised residual
    # <<< SOLUTION


def quantile_calibration(
    mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor, n_levels: int = 19
) -> tuple[torch.Tensor, torch.Tensor, float]:
    # >>> SOLUTION
    u = pit(mu, sigma, y)
    levels = torch.arange(1, n_levels + 1, dtype=u.dtype) / (n_levels + 1)
    # right=True: index = number of sorted PITs <= p_j, so ties with a level count as "below".
    counts = torch.searchsorted(torch.sort(u).values, levels, right=True)
    observed = counts.to(u.dtype) / u.numel()
    return levels, observed, float((observed - levels).abs().mean())
    # <<< SOLUTION


def ence(
    mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor, n_bins: int = 10
) -> tuple[torch.Tensor, torch.Tensor, float]:
    # >>> SOLUTION
    # Equal-mass bins on sigma: predicted sigmas are skewed, equal-width bins would be mostly empty.
    groups = torch.tensor_split(torch.argsort(sigma, stable=True), n_bins)
    rmv = torch.stack([sigma[g].pow(2).mean().sqrt() for g in groups])
    rmse = torch.stack([(y[g] - mu[g]).pow(2).mean().sqrt() for g in groups])
    return rmv, rmse, float(((rmv - rmse).abs() / rmv).mean())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: pit O(n); quantile_calibration O(n log n + M log n) with sort + searchsorted
#   (the broadcast (M, n) comparison is O(n M) time and memory); ence O(n log n) for the sort.
#   Fully vectorised ENCE: bin ids = torch.repeat_interleave(torch.arange(B), sizes), then
#   index_add_ / bincount of sigma^2 and squared errors in sorted order.
# * Two definitions of "calibrated" for regression, and neither implies the other:
#     - Quantile (probabilistic) calibration, Kuleshov et al. 2018: P(Y <= F_x^{-1}(p)) = p for
#       all p, i.e. the PIT is uniform. It is MARGINAL over x: the test with shuffled sigmas has
#       quantile ECE ~0.02 although each sigma says nothing about its own error (Levi et al. 2019).
#     - Variance calibration, Levi et al. 2019: E[(Y - mu)^2 | sigma] = sigma^2, checked per
#       sigma-bin by ENCE. It sees only second moments: Student-t noise with the right variance
#       has small ENCE but a non-uniform PIT (Gaussian too wide in the centre, too narrow in the
#       tails), which quantile ECE catches.
#   Say which one you report; ideally report both, plus a proper score (NLL or CRPS).
# * Reading the curve observed_j vs p_j (and the PIT histogram):
#     - over-confident (sigma too small): observed > p for small p and < p for large p, an
#       S-shape; the PIT histogram is U-shaped (too many targets in both tails).
#     - under-confident: the opposite S-shape, a hump-shaped PIT histogram.
#     - biased mean: the whole curve shifts above or below the diagonal; the PIT histogram is skewed.
# * Variants you will meet: Kuleshov's sum_j w_j (p_j - observed_j)^2; the miscalibration area
#   (area between the curve and the diagonal, ~ quantile ECE on a fine grid); centred-interval
#   coverage, where level p means the central interval [Q(0.5 - p/2), Q(0.5 + p/2)] and
#   observed = fraction inside (Uncertainty Toolbox defaults to this). State the convention.
# * Pitfalls:
#     - calibration is not quality: predicting the marginal distribution of y for every x is
#       perfectly calibrated and useless. Gneiting: maximise sharpness (small sigma) subject to
#       calibration; report mean sigma next to the calibration error.
#     - ENCE divides by RMV, so bins with tiny sigma dominate; with few samples per bin RMSE_b is
#       noisy and ENCE is biased upwards (like ECE in un01). Report n per bin; keep n / n_bins
#       in the hundreds.
#     - ensembles (un06): the predictive is a mixture, so PIT = mean_m Phi((y - mu_m) / sigma_m).
#       A Gaussian with the mixture's mean and total variance gives a different (wrong) PIT.
#     - float32: Phi saturates at 1 for z > ~5.4 (float64: ~8.3); use float64 for tails.
# * Follow-ups:
#     - "How would you fix it?" un15: sigma scaling (one scalar, like temperature scaling) and
#       quantile recalibration (non-parametric, fixes the shape too).
#     - "Multivariate outputs (world-model latents)?" Per-dimension PITs ignore correlations.
#       Use the Mahalanobis norm: (y - mu)^T Sigma^{-1} (y - mu) ~ chi^2_D under the model, so its
#       chi^2 CDF is a 1-D PIT; or check the coverage of energy-score / conformal regions (un09).
#     - "Coverage of a 90% interval?" observed(0.95) - observed(0.05) with this function.
# * Related: un01 (classification ECE), un06 (where mu and sigma come from), un09 (conformal
#   intervals), un15 (recalibration).
# <<< HIDE
