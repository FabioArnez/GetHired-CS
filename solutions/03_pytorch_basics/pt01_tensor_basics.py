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

# >>> HIDE
HINTS = [
    "shares_storage: data_ptr() moves with slicing (x[1:] starts 3 elements later). Compare the "
    "storages, not the first elements: t.untyped_storage().data_ptr().",
    "flatten_transposed: x.t() is not contiguous, so .view(-1) fails. Use .reshape(-1) (copies when it "
    "must) or .contiguous().view(-1).",
    "to_float32_contiguous: x.to(torch.float32) and .contiguous() are both no-ops when nothing needs to change.",
    "count_parameters: sum(p.numel() for p in model.parameters() if ...). parameters() de-duplicates tied weights.",
]
# <<< HIDE


def shares_storage(a: torch.Tensor, b: torch.Tensor) -> bool:
    # >>> SOLUTION
    # Compare the start of the storage blocks, not a.data_ptr() (the first element's address,
    # which differs between x and x[1:] although they share memory).
    return a.untyped_storage().data_ptr() == b.untyped_storage().data_ptr()
    # <<< SOLUTION


def flatten_transposed(x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # x.t() has strides (1, M): its rows are not contiguous in memory, so view(-1) cannot
    # express the result. reshape copies into a new row-major buffer.
    return x.t().reshape(-1)
    # <<< SOLUTION


def to_float32_contiguous(x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # Both calls return self when nothing changes, so the already-good case costs nothing.
    return x.to(torch.float32).contiguous()
    # <<< SOLUTION


def count_parameters(model: nn.Module, trainable_only: bool = False) -> int:
    # >>> SOLUTION
    return sum(p.numel() for p in model.parameters() if p.requires_grad or not trainable_only)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Storage vs first element: x[1:].data_ptr() == x.data_ptr() + 3 * x.element_size(). Two views can
#   share storage without overlapping (x[:1] and x[1:]); "shares storage" is not "overlaps".
#   (Empty tensors may have no storage at all; that is why the problem says non-empty.)
# * view vs reshape: prefer view when you WANT an error if a copy would be needed (e.g. in
#   hot loops, or when you rely on writes propagating back). Use reshape when you do not care.
#   After transpose/permute, "merge dims" needs reshape (see pt02's merge_heads).
# * is_contiguous() means "strides are exactly those of a row-major layout of this shape".
#   Many kernels (and .view) need it; .contiguous() is the explicit copy.
# * dtype pitfalls: integer tensors cannot .mean() ("could not infer output dtype"); float64
#   input into a float32 layer gives "mat1 and mat2 must have the same dtype". Type promotion:
#   int tensor + 0.5 -> float32 (default dtype), float32 tensor + float64 0-dim tensor -> float32
#   (dimensioned tensors win over 0-dim ones), int / int -> float (true division).
# * device: tensors in one op must live on one device ("Expected all tensors to be on the same
#   device"). Create new tensors with device=x.device, dtype=x.dtype, or torch.zeros_like(x).
# * Follow-ups an interviewer may ask:
#     - "How many bytes does this model take in bf16?" -> count_parameters * 2 (plus buffers).
#     - "Does x.t().contiguous() share memory with x?" -> no, it is a copy.
#     - "Why does model.parameters() not double count a tied embedding/LM head?" -> it
#       de-duplicates by identity (remove_duplicate=True); state_dict() does list both names.
# * Related: pt02 (reshape gymnastics), pt06 (Parameters vs buffers).
# <<< HIDE
