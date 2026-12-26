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
        Sigma scaling: the s > 0 that minimizes the mean Gaussian NLL of y under N(mu, (s * sigma)^2).
        The recalibrated prediction is N(mu, (s * sigma)^2). There is a closed form (derive it);
        optimizing log s with LBFGS as in un02 is also accepted.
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


def fit_sigma_scale(mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> float:
    # TODO: your code here
    raise NotImplementedError


class QuantileRecalibrator:
    def __init__(self) -> None:
        self.pits: torch.Tensor | None = None

    def fit(self, mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> QuantileRecalibrator:
        # TODO: your code here
        raise NotImplementedError

    def cdf(self, mu: torch.Tensor, sigma: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def quantile(self, mu: torch.Tensor, sigma: torch.Tensor, tau: float) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def interval(
        self, mu: torch.Tensor, sigma: torch.Tensor, alpha: float = 0.1
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Given: central (1 - alpha) prediction interval."""
        return self.quantile(mu, sigma, alpha / 2), self.quantile(mu, sigma, 1 - alpha / 2)
