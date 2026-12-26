"""np14 · Batch Norm Forward and Backward  (hard · 35 min)

Skills: per-feature statistics, train/eval modes, backprop through mean and variance   Similar: CS231n assignment 2
Why it matters: batch norm is the standard "derive a non-trivial backward pass" question, and the
train/eval asymmetry (batch statistics vs running statistics) is behind many real bugs: a model
that is fine in training and wrong at test time, or that breaks with batch size 1.

Problem
-------
Complete the class `BatchNorm1d(num_features, momentum=0.1, eps=1e-5)` for inputs x (N, D).
`__init__` is given: gamma = ones(D), beta = zeros(D), running_mean = zeros(D),
running_var = ones(D), and a flag `training` (True by default).

  * forward(x) -> out (N, D)
      training mode (self.training is True), N >= 2:
          mu  = mean of x over the batch             (D,)
          var = biased variance over the batch       (D,)   (divide by N)
          out = gamma * (x - mu) / sqrt(var + eps) + beta
        and update the running statistics in place, with PyTorch's convention:
          running_mean = (1 - momentum) * running_mean + momentum * mu
          running_var  = (1 - momentum) * running_var  + momentum * var_unbiased
        where var_unbiased = var * N / (N - 1). Keep in `self` whatever backward needs.
      eval mode (self.training is False):
          out = gamma * (x - running_mean) / sqrt(running_var + eps) + beta
        and do not touch the running statistics.
  * backward(dout) -> (dx, dgamma, dbeta)
        gradients of the loss given dout = dL/dout (N, D), for the most recent training-mode
        forward. Shapes (N, D), (D,), (D,). Use the compact closed form, not a node-by-node graph.

Examples
--------
    bn = BatchNorm1d(2)
    x = np.array([[1.0, 10.0], [3.0, 30.0]])
    bn.forward(x)        -> [[-1, -1], [1, 1]]   (approximately: eps = 1e-5)
    bn.running_mean      -> [0.2, 2.0]           = 0.9 * 0 + 0.1 * [2, 20]
    bn.running_var       -> [1.1, 20.9]          = 0.9 * 1 + 0.1 * [2, 200]   (unbiased variances)

Shapes
------
    x, out, dout, dx (N, D)      mu, var, gamma, beta, dgamma, dbeta, running_* (D,)

Aim for
-------
Fully vectorised. Derive the compact dx formula; with x_hat = (x - mu) / sqrt(var + eps):
    dx = gamma / (N * sqrt(var + eps)) * (N * dout - sum(dout) - x_hat * sum(dout * x_hat))
with the sums over the batch axis.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Forward in training mode: cache x_hat = (x - mu) * inv_std and inv_std = 1 / sqrt(var + eps); "
    "those two (plus gamma) are all the backward pass needs.",
    "dbeta = dout.sum(0) and dgamma = (dout * x_hat).sum(0): beta and gamma act per feature and are "
    "broadcast over the batch, so their gradients sum over it.",
    "For dx, let g = dout * gamma (the gradient w.r.t. x_hat). mu and var depend on every row, so "
    "dx has three terms: the direct one g * inv_std, one through the mean, one through the variance.",
    "Putting them together: dx = inv_std / N * (N * g - g.sum(0) - x_hat * (g * x_hat).sum(0)). "
    "Remember: running_var gets var * N / (N - 1), but the normalisation uses the biased var.",
]
# <<< HIDE


class BatchNorm1d:
    def __init__(self, num_features: int, momentum: float = 0.1, eps: float = 1e-5):
        self.gamma = np.ones(num_features)
        self.beta = np.zeros(num_features)
        self.running_mean = np.zeros(num_features)
        self.running_var = np.ones(num_features)
        self.momentum = momentum
        self.eps = eps
        self.training = True
        self.cache: tuple | None = None

    def forward(self, x: np.ndarray) -> np.ndarray:
        # >>> SOLUTION
        if not self.training:
            inv_std = 1.0 / np.sqrt(self.running_var + self.eps)
            return self.gamma * (x - self.running_mean) * inv_std + self.beta

        N = x.shape[0]
        mu = x.mean(axis=0)
        var = x.var(axis=0)  # biased (ddof=0): this is what normalises the batch
        inv_std = 1.0 / np.sqrt(var + self.eps)
        x_hat = (x - mu) * inv_std
        out = self.gamma * x_hat + self.beta

        # Running statistics (PyTorch convention): unbiased variance, exponential moving average.
        # In place, so that anyone holding a reference to the arrays sees the update.
        self.running_mean *= 1.0 - self.momentum
        self.running_mean += self.momentum * mu
        self.running_var *= 1.0 - self.momentum
        self.running_var += self.momentum * var * N / (N - 1)

        self.cache = (x_hat, inv_std)
        return out
        # <<< SOLUTION

    def backward(self, dout: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        # >>> SOLUTION
        if self.cache is None:
            raise RuntimeError("backward needs a training-mode forward first")
        x_hat, inv_std = self.cache
        N = dout.shape[0]

        dbeta = dout.sum(axis=0)
        dgamma = (dout * x_hat).sum(axis=0)

        g = dout * self.gamma  # dL/dx_hat
        # Direct path, minus the part that flows through the mean, minus the part through the variance.
        dx = inv_std / N * (N * g - g.sum(axis=0) - x_hat * (g * x_hat).sum(axis=0))
        return dx, dgamma, dbeta
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(N D) time and memory for forward and backward.
# * Derivation of dx (per feature; write s = inv_std, g = dL/dx_hat):
#     x_hat_i = (x_i - mu) s,   dmu/dx_j = 1/N,   dvar/dx_j = 2 (x_j - mu) / N,   ds/dvar = -s^3 / 2.
#     dL/dx_j = s g_j - (s/N) sum_i g_i - (s/N) x_hat_j sum_i g_i x_hat_i.
#   The second term is the mean path, the third the variance path. Sanity checks: sum_j dx_j = 0
#   exactly, and sum_j dx_j x_hat_j ~ 0 (exactly 0 when eps = 0). The output does not change when
#   you shift (or, for eps = 0, rescale) a feature across the batch, so the gradient has no
#   component along those directions.
# * Biased vs unbiased: the batch is normalised with the biased variance (divide by N), but the
#   running variance stores the unbiased one (divide by N - 1), because it estimates the population
#   variance used at test time. PyTorch's `momentum` is the weight of the NEW value (0.1), the
#   opposite of the usual EMA "decay" (0.9) -- a classic off-by-convention bug.
# * Common bugs: normalising with the running stats in training mode; updating running stats in eval
#   mode; forgetting eps (a constant feature gives 0/0 = nan); summing over the wrong axis;
#   N = 1 in training mode (variance 0, unbiased variance undefined: PyTorch raises an error).
# Follow-ups
#   - "Why does batch norm behave differently at test time, and what breaks?": train uses the batch,
#     eval uses running averages. Small or non-i.i.d. batches (RL rollouts, per-sequence batches,
#     batch size 1 at inference) make the two disagree; fixes are LayerNorm / GroupNorm, or
#     recomputing the statistics ("precise BN").
#   - "LayerNorm backward?": the same formula with the statistics taken over the feature axis
#     (axis=1) for each sample; no running statistics, identical train and eval behaviour.
#   - "Conv nets (BatchNorm2d)?": statistics per channel over (N, H, W): reshape to (N*H*W, C).
#   - "Why does BN help?": smoother loss landscape / better conditioning; it also couples samples
#     in a batch (a leak that matters for contrastive and SSL methods -- one reason JEPA-style
#     models and transformers prefer LayerNorm).
# Related: np12 (MLP backprop), np13 (gradient checking).
# <<< HIDE
