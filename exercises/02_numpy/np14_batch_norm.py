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
        # TODO: your code here
        raise NotImplementedError

    def backward(self, dout: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        # TODO: your code here
        raise NotImplementedError
