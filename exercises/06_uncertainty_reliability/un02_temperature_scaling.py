"""un02 · Temperature Scaling  (medium · 25 min)

Skills: one-parameter fitting in PyTorch, log-parametrization, LBFGS closures     Similar: Guo et al. 2017
Why it matters: the default post-hoc calibration baseline, and a compact test of PyTorch
fluency (detach the inputs, optimize an unconstrained parameter, write an LBFGS closure).
Expect the follow-ups: why it cannot change accuracy, why fit on held-out data, and when a
single scalar is not enough (dataset shift, class-dependent miscalibration).

Problem
-------
PyTorch.

Temperature scaling divides the logits of a trained classifier by one scalar T > 0,
p = softmax(z / T). T > 1 softens over-confident predictions, T < 1 sharpens under-confident
ones; the argmax, hence the accuracy, never changes. T is fitted on a held-out validation set by
minimizing the mean negative log-likelihood (cross-entropy) of the labels.

Implement

  * fit_temperature(logits, labels, max_iter=100) -> float
        logits (N, C) float tensor, labels (N,) int64 tensor. Optimize t = log T (T = exp(t)
        is then positive without any constraint), starting from T = 1, and return T as a Python
        float. Use torch.optim.LBFGS (recommended, with line_search_fn="strong_wolfe"; LBFGS
        needs a closure that recomputes the loss) or Adam with a few hundred steps.
        Do not modify the inputs, and do not let gradients flow back into them (the logits may
        arrive with requires_grad=True).

Examples
--------
    z = true logits of a calibrated model;  labels ~ softmax(z)
    fit_temperature(2.0 * z, labels)   ->  about 2.0     (over-confident by a factor 2)
    fit_temperature(0.5 * z, labels)   ->  about 0.5     (under-confident)

Shapes
------
    logits (N, C), labels (N,)  ->  float

Aim for
-------
A dozen lines. Say why you optimize log T, and why the fit must use held-out data.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def fit_temperature(logits: torch.Tensor, labels: torch.Tensor, max_iter: int = 100) -> float:
    # TODO: your code here
    raise NotImplementedError
