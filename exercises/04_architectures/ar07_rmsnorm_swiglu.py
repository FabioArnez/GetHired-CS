"""ar07 · RMSNorm and SwiGLU Feed-Forward  (easy · 20 min)

Skills: reductions over the feature dim, gated MLPs, sizing rules     Similar: Llama / Mistral FFN, Shazeer (2020)
Why it matters: these two replace LayerNorm and the GELU MLP in Llama, Mistral, Qwen and most
recent LLMs. They are quick to write, so interviewers use them to check details: where eps
goes, why no mean subtraction, which projection is the gate, and why the hidden size is not 4d.

Problem
-------
Implement:

  * `RMSNorm(dim, eps=1e-6)` with a learnable `weight` of shape (dim,), initialized to ones.
    `forward(x)` normalizes over the last dim:

        y = x / sqrt(mean(x^2) + eps) * weight

    (no mean subtraction, no bias). It must match nn.RMSNorm(dim, eps=eps).
  * `SwiGLU(dim, hidden_dim)` with three bias-free linear layers:
    `w1 = nn.Linear(dim, hidden_dim)` (gate), `w3 = nn.Linear(dim, hidden_dim)` (up),
    `w2 = nn.Linear(hidden_dim, dim)` (down), and

        forward(x) = w2( silu(w1(x)) * w3(x) )        silu(z) = z * sigmoid(z)

  * `llama_hidden_dim(dim, multiple_of=256, ffn_dim_multiplier=None) -> int`: the Llama sizing
    rule. Start from 4 * dim, take int(2/3 of it), multiply by ffn_dim_multiplier if given
    (again int()), then round UP to a multiple of `multiple_of`.

Examples
--------
    RMSNorm(3)(torch.tensor([3., 4., 0.]))   ->  [3, 4, 0] / sqrt(25/3 + 1e-6) = [1.0392, 1.3856, 0.]
    llama_hidden_dim(4096)                   ->  11008     (Llama 2 7B)
    llama_hidden_dim(4096, 1024, 1.3)        ->  14336     (Llama 3 8B)

Shapes
------
    RMSNorm: (..., dim) -> (..., dim)      mean over the last dim with keepdim=True
    SwiGLU:  (..., dim) -> w1, w3: (..., hidden) -> product (..., hidden) -> w2: (..., dim)

Aim for
-------
Two-line forwards. Know the parameter count of SwiGLU (3 * dim * hidden_dim).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        # TODO: store eps; self.weight = nn.Parameter of ones, shape (dim,)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class SwiGLU(nn.Module):
    def __init__(self, dim: int, hidden_dim: int):
        super().__init__()
        # TODO: self.w1 (gate) and self.w3 (up) = nn.Linear(dim, hidden_dim, bias=False);
        #       self.w2 (down) = nn.Linear(hidden_dim, dim, bias=False)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


def llama_hidden_dim(dim: int, multiple_of: int = 256, ffn_dim_multiplier: float | None = None) -> int:
    # TODO: your code here
    raise NotImplementedError
