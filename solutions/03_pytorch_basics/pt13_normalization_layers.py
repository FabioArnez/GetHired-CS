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

# >>> HIDE
HINTS = [
    "LayerNorm: mean = x.mean(-1, keepdim=True); var = x.var(-1, keepdim=True, unbiased=False) (or "
    "((x - mean) ** 2).mean(-1, keepdim=True)); (x - mean) * torch.rsqrt(var + eps).",
    "RMSNorm: eps = self.eps if self.eps is not None else torch.finfo(x.dtype).eps; "
    "x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps) * self.weight.",
    "BatchNorm: dims = (0,) if x.dim() == 2 else (0, 2); shape = (1, C) or (1, C, 1). In training: "
    "mean = x.mean(dims), var = x.var(dims, unbiased=False); n = x.numel() // C.",
    "Update the buffers inside `with torch.no_grad():` using in-place ops: "
    "self.running_var.mul_(1 - m).add_(m * var * n / (n - 1)); self.num_batches_tracked += 1.",
]
# <<< HIDE


class MyLayerNorm(nn.Module):
    def __init__(self, normalized_shape: int, eps: float = 1e-5, elementwise_affine: bool = True):
        super().__init__()
        self.eps = eps
        # >>> SOLUTION
        if elementwise_affine:
            self.weight = nn.Parameter(torch.ones(normalized_shape))
            self.bias = nn.Parameter(torch.zeros(normalized_shape))
        else:
            self.register_parameter("weight", None)
            self.register_parameter("bias", None)
        # === STUB
        # # TODO: weight = ones, bias = zeros (nn.Parameter), or both None when elementwise_affine=False
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        mean = x.mean(dim=-1, keepdim=True)  # (..., 1)
        var = x.var(dim=-1, keepdim=True, unbiased=False)  # biased: divide by D
        y = (x - mean) * torch.rsqrt(var + self.eps)  # eps INSIDE the square root
        if self.weight is not None:
            y = y * self.weight + self.bias
        return y
        # <<< SOLUTION


class MyRMSNorm(nn.Module):
    def __init__(self, normalized_shape: int, eps: float | None = None, elementwise_affine: bool = True):
        super().__init__()
        self.eps = eps
        # >>> SOLUTION
        if elementwise_affine:
            self.weight = nn.Parameter(torch.ones(normalized_shape))
        else:
            self.register_parameter("weight", None)
        # === STUB
        # # TODO: weight = ones (nn.Parameter), or None when elementwise_affine=False
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        eps = self.eps if self.eps is not None else torch.finfo(x.dtype).eps
        y = x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + eps)  # no mean subtraction, no bias
        return y * self.weight if self.weight is not None else y
        # <<< SOLUTION


class MyBatchNorm1d(nn.Module):
    def __init__(self, num_features: int, eps: float = 1e-5, momentum: float = 0.1):
        super().__init__()
        self.num_features, self.eps, self.momentum = num_features, eps, momentum
        # >>> SOLUTION
        self.weight = nn.Parameter(torch.ones(num_features))
        self.bias = nn.Parameter(torch.zeros(num_features))
        self.register_buffer("running_mean", torch.zeros(num_features))
        self.register_buffer("running_var", torch.ones(num_features))
        self.register_buffer("num_batches_tracked", torch.tensor(0, dtype=torch.long))
        # === STUB
        # # TODO: parameters weight, bias; buffers running_mean, running_var, num_batches_tracked
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        C = self.num_features
        dims = (0,) if x.dim() == 2 else (0, 2)  # every axis except the channel axis 1
        shape = (1, C) if x.dim() == 2 else (1, C, 1)
        if self.training:
            mean = x.mean(dim=dims)  # (C,)
            var = x.var(dim=dims, unbiased=False)  # biased: used to normalise this batch
            n = x.numel() // C  # values per channel
            with torch.no_grad():  # buffers are statistics, not part of the graph
                m = self.momentum
                self.running_mean.mul_(1 - m).add_(m * mean)
                self.running_var.mul_(1 - m).add_(m * var * n / (n - 1))  # unbiased estimate
                self.num_batches_tracked += 1
        else:
            mean, var = self.running_mean, self.running_var
        y = (x - mean.view(shape)) * torch.rsqrt(var.view(shape) + self.eps)
        return y * self.weight.view(shape) + self.bias.view(shape)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Which axes: LayerNorm/RMSNorm normalise each token over its features (independent of the
#   batch: identical in train and eval, fine with batch size 1 and variable lengths: the
#   default in transformers). BatchNorm normalises each channel over the batch (and length):
#   it couples samples, needs running statistics for inference, and breaks with tiny batches.
# * Biased vs unbiased: the forward pass uses the biased batch variance (what the batch
#   actually has). The running estimate is meant to estimate the population variance, hence
#   n / (n - 1). Mixing them up gives a small mismatch that only shows up as slightly different
#   eval accuracy: exactly the kind of bug "match PyTorch" tests catch.
# * Why no_grad for the buffer update: running_mean.mul_(...).add_(m * mean) with a mean that
#   requires grad would attach the buffer to this step's graph; the next step's backward
#   then fails ("Trying to backward through the graph a second time") or leaks memory.
# * eps inside the sqrt: sqrt(var + eps), not sqrt(var) + eps; both prevent division by 0 but
#   only the first matches PyTorch (and the original papers).
# * RMSNorm (Zhang & Sennrich 2019) drops the mean subtraction and the bias: cheaper, and in
#   LLMs as good as LayerNorm. Its default eps depends on dtype in PyTorch (finfo.eps), unlike
#   LLaMA's fixed 1e-5/1e-6. Compute norms in float32 under mixed precision.
# * momentum=None in PyTorch means a cumulative moving average (factor 1 / num_batches_tracked);
#   that is the only reason num_batches_tracked exists. Note PyTorch's "momentum" is the
#   weight of the NEW value, the opposite of the usual EMA convention (0.9 for the old value).
# * BatchNorm pitfalls: forgetting model.eval() at test time (predictions depend on the batch);
#   fine-tuning a frozen backbone whose BN stats still update; batch size 1 in training
#   ("Expected more than 1 value per channel when training"); distributed training needs
#   SyncBatchNorm for correct statistics.
# * Follow-ups: "GroupNorm?" (normalise over groups of channels per sample, batch-independent);
#   "why does pre-LN train more stably than post-LN?" (identity path through the residual
#   stream); "what is QK-norm?" (RMSNorm on queries and keys to stop attention logit growth).
# * Related: pt06 (buffers), pt07 (train/eval), pt11 (no decay on norm weights), 04_architectures.
# <<< HIDE
