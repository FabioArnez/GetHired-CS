"""pt01 · Tensor Basics: dtype, device, view vs reshape  (easy · 15 min)

Skills: storage and strides, contiguity, dtype conversion, nn.Module.parameters()   Similar: ""
Why it matters: every live-coding round in an ML lab assumes you can reason about what a
tensor *is* (a view onto a flat storage) without a debugger. Most "mysterious" PyTorch
errors (view on a transposed tensor, dtype mismatches in matmul) come from these basics.

Background (read this first)
----------
A tensor is a *view* onto a flat 1-D block of memory (its storage), described by a shape,
a stride per dimension ("how many storage elements to jump to move one step along this
dim") and a storage offset.

    x = torch.arange(6).view(2, 3)     # shape (2, 3), stride (3, 1), contiguous
    x.t()                               # shape (3, 2), stride (1, 3): same storage, NOT contiguous
    x[1:]                               # shape (1, 3), storage offset 3: same storage

  * `view`, slicing, `transpose`/`t`, `permute`, `expand`, `unsqueeze` never copy: they
    return a new tensor header over the SAME storage (writes through one are visible
    through the other).
  * `view` only works if the new shape can be expressed with strides over the existing
    memory. On a transposed tensor, flattening cannot: `x.t().view(-1)` raises
    "view size is not compatible with input tensor's size and stride ... Use .reshape(...)".
  * `reshape` = `view` when possible, otherwise a copy. `contiguous()` copies only if the
    tensor is not already laid out row-major. `clone()` always copies.
  * `x.to(dtype)` / `x.float()` return `x` itself (no copy) when nothing changes.
  * `x.data_ptr()` is the address of the tensor's FIRST element (it moves with slicing);
    `x.untyped_storage().data_ptr()` is the address of the storage block itself.
  * `model.parameters()` yields each Parameter once, even if it is registered under two
    names (weight tying); buffers (e.g. BatchNorm running stats) are not parameters.

Problem
-------
Implement:

  * `shares_storage(a, b) -> bool`: True iff the two (non-empty) tensors are views onto
    the same underlying storage, e.g. `x` and `x[1:]`, `x` and `x.t()`. False for a
    `clone()` or any other copy.
  * `flatten_transposed(x) -> Tensor`: for a 2-D tensor x of shape (N, M), return the 1-D
    tensor of length N*M holding x.T in row-major order (i.e. the columns of x, one
    after another). Must not modify x.
  * `to_float32_contiguous(x) -> Tensor`: same values and shape, dtype float32, contiguous,
    same device. If x is already float32 and contiguous, return it without copying.
  * `count_parameters(model, trainable_only=False) -> int`: total number of scalar
    parameters; with `trainable_only=True` count only those with `requires_grad`.
    Tied (shared) parameters count once; buffers do not count.

Examples
--------
    x = torch.arange(6).view(2, 3)
    shares_storage(x, x.t())                 -> True
    shares_storage(x, x.clone())             -> False
    flatten_transposed(x)                    -> tensor([0, 3, 1, 4, 2, 5])
    to_float32_contiguous(x.t()).is_contiguous()  -> True   (dtype float32)
    count_parameters(nn.Linear(3, 4))        -> 16

Aim for
-------
One or two lines each. Say out loud whether each call copies memory.
"""

from __future__ import annotations

import torch
import torch.nn as nn


def shares_storage(a: torch.Tensor, b: torch.Tensor) -> bool:
    # TODO: your code here
    raise NotImplementedError


def flatten_transposed(x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def to_float32_contiguous(x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def count_parameters(model: nn.Module, trainable_only: bool = False) -> int:
    # TODO: your code here
    raise NotImplementedError
