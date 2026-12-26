"""ar13 · LoRA Linear Layer  (medium · 25 min)

Skills: freezing, low-rank updates, weight merging, module surgery    Similar: LoRA (Hu et al., 2021), HF PEFT
Why it matters: parameter-efficient fine-tuning is how most teams adapt large models, and "write a
LoRA layer" is a common short live-coding question. The follow-ups check that you understand the
initialisation, the scaling, merging for inference and why the memory saving is real.

Problem
-------
1. `LoRALinear(base: nn.Linear, r: int, alpha: float)` wraps a pretrained linear layer W (out x in):

       y = base(x) + scaling * x A^T B^T,      scaling = alpha / r

   Attributes (the tests use these names):
     * `self.base`: the given nn.Linear, FROZEN (requires_grad False for its weight and bias).
     * `self.lora_A`: nn.Parameter (r, in_features), random init (e.g. kaiming_uniform_(a=sqrt(5)),
       the nn.Linear default), so that it is not all zeros.
     * `self.lora_B`: nn.Parameter (out_features, r), initialised to ZEROS, so the layer computes
       exactly base(x) at initialisation.
     * `self.scaling = alpha / r` and `self.merged` (bool, False at start).
   Only lora_A and lora_B require grad.

   * `forward(x)` accepts any leading dims (..., in_features) -> (..., out_features).
   * `merge()`: fold the update into the frozen weight, W <- W + scaling * B A, then set merged = True;
     afterwards forward must NOT add the LoRA branch again (outputs are unchanged by merging).
     Calling merge() twice is a no-op.
   * `unmerge()`: undo it, W <- W - scaling * B A, merged = False (no-op if not merged).
   Neither may be recorded by autograd (use torch.no_grad()).

2. `add_lora(model, r, alpha) -> model`: freeze every parameter of `model`, then replace every
   nn.Linear inside it (at any depth, e.g. inside nested nn.Sequential) by LoRALinear(that_linear, r,
   alpha), in place. Return the model. Afterwards the only trainable parameters are the LoRA ones.

Examples
--------
    base = nn.Linear(64, 32)
    layer = LoRALinear(base, r=4, alpha=8)       # scaling 2.0
    layer(x) == base(x)                          # at init, since lora_B = 0
    trainable parameters: 4 * (64 + 32) = 384    vs 64 * 32 + 32 = 2080 in the base layer

Shapes
------
    x (..., in) -> x @ A^T (..., r) -> @ B^T (..., out);   B @ A is (out, in), the shape of W

Aim for
-------
Never materialise B @ A in forward (two thin matmuls cost O(r (in + out)) per token instead of
O(in * out)); materialise it only in merge / unmerge.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "Freeze with self.base.weight.requires_grad_(False) (and the bias). New nn.Parameter tensors you create "
    "afterwards require grad by default.",
    "forward: out = self.base(x); if not merged, add (x @ self.lora_A.T @ self.lora_B.T) * self.scaling. "
    "The matmuls work for any leading dims.",
    "merge: with torch.no_grad(): self.base.weight += self.scaling * (self.lora_B @ self.lora_A); flip the flag. "
    "unmerge is the same with -=.",
    "add_lora: loop over list(module.named_children()); if a child is nn.Linear, setattr(module, name, "
    "LoRALinear(child, r, alpha)); otherwise recurse into it. Freeze all parameters BEFORE inserting LoRA.",
]
# <<< HIDE


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int, alpha: float):
        super().__init__()
        # >>> SOLUTION
        if r <= 0:
            raise ValueError("rank r must be positive")
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)  # the pretrained weights stay fixed
        self.r, self.alpha, self.scaling = r, alpha, alpha / r
        self.lora_A = nn.Parameter(torch.empty(r, base.in_features))
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))  # random, like nn.Linear
        self.lora_B = nn.Parameter(torch.zeros(base.out_features, r))  # zero: starts at the base function
        self.merged = False
        # === STUB
        # # TODO: store and freeze self.base; set self.scaling = alpha / r and self.merged = False;
        # #       create self.lora_A (r, in_features) with a random init and
        # #       self.lora_B (out_features, r) filled with zeros, both nn.Parameter.
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        out = self.base(x)
        if self.merged:
            return out  # the update already lives in base.weight
        return out + (x @ self.lora_A.T @ self.lora_B.T) * self.scaling  # (..., r) then (..., out)
        # <<< SOLUTION

    def merge(self) -> None:
        # >>> SOLUTION
        if self.merged:
            return
        with torch.no_grad():
            self.base.weight += self.scaling * (self.lora_B @ self.lora_A)  # (out, in)
        self.merged = True
        # <<< SOLUTION

    def unmerge(self) -> None:
        # >>> SOLUTION
        if not self.merged:
            return
        with torch.no_grad():
            self.base.weight -= self.scaling * (self.lora_B @ self.lora_A)
        self.merged = False
        # <<< SOLUTION


def add_lora(model: nn.Module, r: int, alpha: float) -> nn.Module:
    # >>> SOLUTION
    for p in model.parameters():
        p.requires_grad_(False)  # freeze first, so the new LoRA parameters stay trainable

    def replace(module: nn.Module) -> None:
        for name, child in list(module.named_children()):
            if isinstance(child, nn.Linear):
                setattr(module, name, LoRALinear(child, r, alpha))
            else:
                replace(child)

    replace(model)
    return model
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why B = 0 and A random: the adapted model starts exactly at the pretrained one (no initial damage),
#   and it can still learn. If both were zero, dL/dA = scaling * B^T (...) = 0 and dL/dB = (...) A^T = 0:
#   stuck forever. With B = 0 only B gets a gradient at step 0; A starts moving once B is non-zero
#   (the tests check this).
# * Why scaling = alpha / r: the update B A x is a sum over r rank-one terms, so its size grows with r.
#   Dividing by r keeps the effective step size roughly independent of r, so you can change r without
#   re-tuning the learning rate (rsLoRA argues alpha / sqrt(r) is the right scaling for large r).
# * Memory: the big saving is the OPTIMISER state. Adam keeps two extra tensors per trainable parameter,
#   so fine-tuning 4096 x 4096 matrices with r = 8 stores 2 * 8 * (4096 + 4096) numbers per matrix instead
#   of 2 * 4096^2 (0.4%). Activations are still stored for the backward pass, and the frozen weights
#   still sit in memory (QLoRA keeps them in 4-bit NF4 and trains LoRA in bf16).
# * Merging: after training, W' = W + scaling * B A gives a plain Linear with ZERO extra inference latency.
#   Keep adapters unmerged to serve many fine-tunes on one base model (swap or batch adapters). With
#   quantised or low-precision weights, merge then unmerge is not exact, and merging into a 4-bit base
#   needs dequantise -> add -> requantise, which adds quantisation error.
# * Pitfalls: forgetting to freeze the bias; initialising B randomly (the model changes at step 0);
#   adding the branch again after merge(); doing the merge under autograd (the in-place update of a leaf
#   raises, or silently builds a graph); materialising B @ A inside forward.
# * Follow-ups an interviewer may ask:
#   - Which layers get LoRA? The paper used W_q and W_v; today usually all attention and MLP projections.
#   - Why does a low rank suffice? Fine-tuning updates have low "intrinsic dimension": the task-specific
#     change of W is well approximated by a low-rank matrix, even when W itself is full rank.
#   - Variants: DoRA (separate magnitude and direction), LoRA+ (larger lr for B), dropout on the LoRA
#     input branch, VeRA (shared frozen random A, B with trainable scaling vectors).
# * Related: pt09 (optimisers and their state), ds01 (memory arithmetic), un13 (quantisation noise).
# <<< HIDE
