"""pt13 · Normalisation Layers: LayerNorm, RMSNorm, BatchNorm1d  (medium · 30 min)

Skills: reductions with keepdim, biased vs unbiased variance, buffers, train/eval behaviour
Similar: "implement LayerNorm / BatchNorm" (classic ML coding question)
Why it matters: normalisation layers are small enough to write in an interview and full of
details interviewers check: which axes are reduced, biased variance in the forward pass but
unbiased in BatchNorm's running estimate, eps inside the square root, running statistics as
buffers updated without gradients, and the train/eval switch. RMSNorm is what modern LLMs use.

Problem
-------
Write three modules that match PyTorch exactly (the tests load PyTorch's state_dict into
yours and compare outputs and gradients). Keep these parameter/buffer names.

  * `MyLayerNorm(normalized_shape: int, eps=1e-5, elementwise_affine=True)`: normalise over
    the LAST dimension: y = (x - mean) / sqrt(var + eps) * weight + bias, with the biased
    variance (divide by D). weight = ones(D), bias = zeros(D); with elementwise_affine=False
    no parameters at all.
  * `MyRMSNorm(normalized_shape: int, eps=None, elementwise_affine=True)`: no centring, no bias:
    y = x / sqrt(mean(x^2 over last dim) + eps) * weight, weight = ones(D). eps=None means
    torch.finfo(x.dtype).eps (so it depends on the input dtype), like nn.RMSNorm.
  * `MyBatchNorm1d(num_features: int, eps=1e-5, momentum=0.1)`: input (N, C) or (N, C, L);
    statistics per channel C over all other axes. Parameters weight = ones(C), bias = zeros(C);
    buffers running_mean = zeros(C), running_var = ones(C), num_batches_tracked = tensor(0)
    (int64).
      - training mode: normalise with the batch mean and BIASED batch variance; then update
            running_mean = (1 - momentum) * running_mean + momentum * batch_mean
            running_var  = (1 - momentum) * running_var  + momentum * batch_var_UNBIASED
        (unbiased: divide by n - 1, n = number of values per channel) and add 1 to
        num_batches_tracked. The buffer updates must not be tracked by autograd.
      - eval mode: normalise with running_mean / running_var; update nothing.

Examples
--------
    ln = MyLayerNorm(4);  ln(torch.tensor([[1.0, 2.0, 3.0, 4.0]]))  -> [[-1.3416, -0.4472, 0.4472, 1.3416]]
    bn = MyBatchNorm1d(3); bn(torch.randn(8, 3)); bn.num_batches_tracked  -> tensor(1)
    sorted(bn.state_dict())  -> ['bias', 'num_batches_tracked', 'running_mean', 'running_var', 'weight']

Shapes
------
    LayerNorm / RMSNorm: reduce dim=-1 with keepdim=True -> stats (..., 1) broadcast over (..., D)
    BatchNorm1d: (N, C) reduce dim 0; (N, C, L) reduce dims (0, 2); stats (C,) viewed as
    (1, C) or (1, C, 1) to broadcast.

Aim for
-------
No Python loops. Say which variance (biased / unbiased) is used where, and why.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class MyLayerNorm(nn.Module):
    def __init__(self, normalized_shape: int, eps: float = 1e-5, elementwise_affine: bool = True):
        super().__init__()
        self.eps = eps
        # TODO: weight = ones, bias = zeros (nn.Parameter), or both None when elementwise_affine=False
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class MyRMSNorm(nn.Module):
    def __init__(self, normalized_shape: int, eps: float | None = None, elementwise_affine: bool = True):
        super().__init__()
        self.eps = eps
        # TODO: weight = ones (nn.Parameter), or None when elementwise_affine=False
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class MyBatchNorm1d(nn.Module):
    def __init__(self, num_features: int, eps: float = 1e-5, momentum: float = 0.1):
        super().__init__()
        self.num_features, self.eps, self.momentum = num_features, eps, momentum
        # TODO: parameters weight, bias; buffers running_mean, running_var, num_batches_tracked
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
