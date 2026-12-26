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


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int, alpha: float):
        super().__init__()
        # TODO: store and freeze self.base; set self.scaling = alpha / r and self.merged = False;
        #       create self.lora_A (r, in_features) with a random init and
        #       self.lora_B (out_features, r) filled with zeros, both nn.Parameter.
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def merge(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def unmerge(self) -> None:
        # TODO: your code here
        raise NotImplementedError


def add_lora(model: nn.Module, r: int, alpha: float) -> nn.Module:
    # TODO: your code here
    raise NotImplementedError
