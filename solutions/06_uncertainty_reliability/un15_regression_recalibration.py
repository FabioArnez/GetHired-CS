"""un15 · Recalibrating Regression: Sigma Scaling and Quantile Recalibration  (medium · 30 min)

Skills: closed-form NLL fit, empirical CDF with searchsorted, torch.quantile, ndtri (PyTorch)     Similar: Kuleshov et al. 2018; Laves et al. 2020
Why it matters: the regression counterpart of temperature scaling (un02), and the fix you are
expected to propose once un14 shows miscalibrated error bars. The interview content is what
each method can and cannot repair: one scale factor fixes a global scale error only, a
non-parametric map fixes the shape too, and neither can make an uninformative sigma informative
(marginal calibration is not conditional calibration).

Problem
-------
PyTorch. As in un14, a frozen regressor predicts N(mu_i, sigma_i^2); mu, sigma, y are 1-D float
tensors of shape (n,), sigma > 0. Every map is fitted on a held-out calibration split and then
applied to new predictions. Do not modify the inputs and do not let gradients flow into them
(they may arrive with requires_grad=True).

Implement

  * fit_sigma_scale(mu, sigma, y) -> float
        Sigma scaling: the s > 0 that minimises the mean Gaussian NLL of y under N(mu, (s * sigma)^2).
        The recalibrated prediction is N(mu, (s * sigma)^2). There is a closed form (derive it);
        optimising log s with LBFGS as in un02 is also accepted.
  * class QuantileRecalibrator
        Learns a monotone map R: [0, 1] -> [0, 1] such that R(F_i(y)) is calibrated, where
        F_i(y) = Phi((y - mu_i) / sigma_i) is the base model's predicted CDF.
        fit(mu, sigma, y) -> self
            Compute the calibration PITs u_i = Phi((y_i - mu_i) / sigma_i) and store them, sorted
            ascending and detached, in self.pits.
        cdf(mu, sigma, y) -> (m,)
            Recalibrated CDF value R(Phi((y - mu) / sigma)) for new points, where R is the
            empirical CDF of the calibration PITs: R(p) = #{i : u_i <= p} / n.
        quantile(mu, sigma, tau) -> (m,)
            Recalibrated tau-quantile for a Python float tau in (0, 1):
                mu + sigma * Phi^{-1}(Q(tau)),   Q(tau) = torch.quantile(self.pits, tau)
            (default linear interpolation): the base model's Q(tau)-quantile.
        interval(mu, sigma, alpha) is given: the central 1 - alpha interval from two quantiles.

Examples
--------
    sigma reported at half the true noise level (over-confident):
        fit_sigma_scale(mu, sigma, y)  -> about 2.0

    Calibration data with PITs [0.1, 0.4, 0.5, 0.8] (mu = 0, sigma = 1, y = Phi^{-1}(u)):
        rc = QuantileRecalibrator().fit(torch.zeros(4), torch.ones(4), ndtri(tensor([0.1, 0.4, 0.5, 0.8])))
        rc.pits                                            -> [0.1, 0.4, 0.5, 0.8]
        rc.cdf(zeros(3), ones(3), ndtri(tensor([0.05, 0.45, 0.9])))
                                                           -> [0.0, 0.5, 1.0]       (0, 2 and 4 PITs <= p)
        rc.quantile(zeros(1), ones(1), 0.5)                -> [Phi^{-1}(0.45)] = [-0.1257]
                                                              (Q(0.5) interpolates between 0.4 and 0.5)

Shapes
------
    calibration mu, sigma, y (n,)  ->  self.pits (n,);  new mu, sigma, y (m,)  ->  (m,)

Aim for
-------
No loops: torch.special.ndtr / ndtri, one sort in fit, torch.searchsorted in cdf. Derive the
sigma-scaling closed form out loud, and say why the "isotonic regression" step of Kuleshov
et al. reduces to the empirical CDF of the PITs.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "fit_sigma_scale: with r = (y - mu) / sigma, the NLL is mean(log s + log sigma + r^2 / (2 s^2)) + const. "
    "Set its derivative in s to zero.",
    "s = sqrt(mean(r^2)), the root mean square of the standardised residuals. Detach first and return a float.",
    "fit: self.pits = torch.sort(torch.special.ndtr((y - mu) / sigma).detach()).values. cdf: "
    "torch.searchsorted(self.pits, p, right=True) is the number of PITs <= p; divide by n.",
    "quantile: q = torch.quantile(self.pits, tau); return mu + sigma * torch.special.ndtri(q).",
]
# <<< HIDE


def fit_sigma_scale(mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> float:
    # >>> SOLUTION
    # NLL(s) = mean(log s + r^2 / (2 s^2)) + const, r = (y - mu) / sigma.
    # dNLL/ds = 1/s - mean(r^2) / s^3 = 0  ->  s^2 = mean(r^2).
    r = ((y - mu) / sigma).detach()
    return float(r.pow(2).mean().sqrt())
    # <<< SOLUTION


class QuantileRecalibrator:
    def __init__(self) -> None:
        self.pits: torch.Tensor | None = None

    def fit(self, mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> QuantileRecalibrator:
        # >>> SOLUTION
        u = torch.special.ndtr((y - mu) / sigma).detach()
        self.pits = torch.sort(u).values
        return self
        # <<< SOLUTION

    def cdf(self, mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        p = torch.special.ndtr((y - mu) / sigma).detach().to(self.pits.dtype)
        # right=True: count of calibration PITs <= p (the empirical CDF is right-continuous).
        counts = torch.searchsorted(self.pits, p, right=True)
        return counts.to(self.pits.dtype) / self.pits.numel()
        # <<< SOLUTION

    def quantile(self, mu: torch.Tensor, sigma: torch.Tensor, tau: float) -> torch.Tensor:
        # >>> SOLUTION
        # Recalibrated tau-quantile = base quantile at level R^{-1}(tau) = Q(tau).
        q = torch.quantile(self.pits, tau)
        return (mu + sigma * torch.special.ndtri(q)).detach()
        # <<< SOLUTION

    def interval(
        self, mu: torch.Tensor, sigma: torch.Tensor, alpha: float = 0.1
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Given: central (1 - alpha) prediction interval."""
        return self.quantile(mu, sigma, alpha / 2), self.quantile(mu, sigma, 1 - alpha / 2)


# >>> HIDE
# Notes
# -----
# * Complexity: sigma scaling O(n). Quantile recalibration: fit O(n log n) (one sort), cdf
#   O(m log n), quantile O(n) per tau for the order statistic (or O(1) by indexing self.pits).
# * Sigma scaling = temperature scaling for regression (Laves et al. 2020). Unlike un02 it has a
#   closed form: s^2 = mean(r^2). The NLL is convex in log s, so LBFGS gets the same answer.
#   It repairs exactly one thing, a global scale error. It cannot repair:
#     - a wrong shape (heavy tails, skew). With Student-t noise the NLL-optimal s matches the
#       variance, which the tails inflate, so the Gaussian becomes too wide for the bulk: in the
#       test the NLL drops but the quantile ECE stays at ~0.05-0.07, sometimes worse than before;
#     - a biased mean (mu is untouched);
#     - a sigma that is wrong in a sigma-dependent way. Richer maps fitted by NLL:
#       s(sigma) = a * sigma + b, or log s = a log sigma + b, or one scale per output dimension.
#   It keeps the prediction Gaussian, which matters when a downstream consumer (a Kalman filter,
#   a planner's chance constraint) needs a Gaussian.
# * Quantile recalibration (Kuleshov et al. 2018) fits isotonic regression on the pairs
#   (u_i, ECDF(u_i)). These pairs are already monotone, so the isotonic fit returns them
#   unchanged: R is the empirical CDF of the calibration PITs, and the only real choice is how to
#   interpolate (a step function here; sklearn's IsotonicRegression interpolates linearly).
# * The view that makes it click: for a location-scale model, Phi^{-1}(u_i) = z_i =
#   (y_i - mu_i) / sigma_i, so quantile(tau) ~ mu + sigma * (tau-quantile of the calibration z's).
#   The recalibrated predictive replaces the Gaussian noise by the empirical distribution of
#   standardised calibration residuals. That is normalised split conformal with one-sided scores
#   (un08/un09): use the conformal order statistic k = ceil((n + 1)(1 - alpha/2)) on each side
#   instead of torch.quantile's interpolation and you get a finite-sample coverage guarantee.
# * Marginal, not conditional: R is a single map shared by every x, so it fixes the average
#   behaviour only. With shuffled sigmas the test shows 90% marginal coverage, ~100% on the
#   quietest points and far less on the noisiest. Recalibration cannot add information that sigma
#   lacks: improve sigma (un06 ensembles, heteroscedastic heads), or recalibrate locally (per
#   sigma-bin or per slice, Mondrian-style; distribution calibration, Song et al. 2019).
# * Pitfalls:
#     - fitting on the training split (residuals too small, s < 1), or on the test split;
#     - float32 PITs saturate at 0 or 1 for outliers, and ndtri(1) = inf: work in float64 and,
#       if needed, clamp Q(tau) to [eps, 1 - eps];
#     - the recalibrated distribution is no longer Gaussian: report its quantiles/intervals, and
#       compute its NLL from the recalibrated density, not from N(mu, sigma^2);
#     - both maps assume the calibration and deployment distributions match (no guarantee under
#       shift; refit after fine-tuning or quantisation).
# * Follow-ups:
#     - "Which would you use?" Few calibration points or a Gaussian consumer: sigma scaling (one
#       parameter). Hundreds of points and a wrong noise shape: quantile recalibration. Need a
#       guarantee: conformal.
#     - "Classification analogue?" Temperature scaling (un02) vs histogram binning / isotonic
#       regression on the confidence.
#     - "Multi-step world-model rollouts?" Fit one map per horizon (as un09 fits one radius per
#       horizon) and check calibration per horizon with un14.
# * Related: un14 (metrics), un02 (temperature scaling), un08/un09 (conformal), un06 (ensembles).
# <<< HIDE
