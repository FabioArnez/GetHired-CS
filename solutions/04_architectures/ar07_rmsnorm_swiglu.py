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

# >>> HIDE
HINTS = [
    "Hint 1: RMSNorm: rms = x.pow(2).mean(dim=-1, keepdim=True); the eps goes INSIDE the square root: "
    "x * torch.rsqrt(rms + self.eps) * self.weight. Register weight as nn.Parameter(torch.ones(dim)).",
    "Hint 2: SwiGLU: three nn.Linear(..., bias=False); silu goes on w1 (the gate) only, then multiply "
    "elementwise with w3(x), then project down with w2.",
    "Hint 3: llama_hidden_dim: h = int(2 * 4 * dim / 3); h = int(ffn_dim_multiplier * h) if given; "
    "round up with multiple_of * ceil(h / multiple_of), i.e. multiple_of * ((h + multiple_of - 1) // multiple_of).",
]
# <<< HIDE


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        # >>> SOLUTION
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))
        # === STUB
        # # TODO: store eps; self.weight = nn.Parameter of ones, shape (dim,)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        # Compute the statistic in (at least) fp32 even for fp16/bf16 activations, then cast back (as Llama does).
        xf = x.float() if x.dtype in (torch.float16, torch.bfloat16) else x
        normed = xf * torch.rsqrt(xf.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return normed.to(x.dtype) * self.weight
        # <<< SOLUTION


class SwiGLU(nn.Module):
    def __init__(self, dim: int, hidden_dim: int):
        super().__init__()
        # >>> SOLUTION
        self.w1 = nn.Linear(dim, hidden_dim, bias=False)  # gate
        self.w3 = nn.Linear(dim, hidden_dim, bias=False)  # up
        self.w2 = nn.Linear(hidden_dim, dim, bias=False)  # down
        # === STUB
        # # TODO: self.w1 (gate) and self.w3 (up) = nn.Linear(dim, hidden_dim, bias=False);
        # #       self.w2 (down) = nn.Linear(hidden_dim, dim, bias=False)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return self.w2(F.silu(self.w1(x)) * self.w3(x))
        # <<< SOLUTION


def llama_hidden_dim(dim: int, multiple_of: int = 256, ffn_dim_multiplier: float | None = None) -> int:
    # >>> SOLUTION
    hidden = int(2 * (4 * dim) / 3)  # keep the parameter count of a 4d GELU MLP (3 matrices instead of 2)
    if ffn_dim_multiplier is not None:
        hidden = int(ffn_dim_multiplier * hidden)
    return multiple_of * ((hidden + multiple_of - 1) // multiple_of)  # round UP, friendly to GPU tiles
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * RMSNorm vs LayerNorm: LayerNorm centers (subtract the mean) and scales (divide by the std),
#   then applies weight and bias. RMSNorm (Zhang & Sennrich, 2019) drops the centering and the
#   bias. It is cheaper (one reduction instead of two) and works as well in practice: the
#   re-scaling invariance is what stabilizes training, the re-centering matters little.
#   RMSNorm(c x) = RMSNorm(x) for c > 0 (up to eps), but it is NOT shift invariant.
# * eps inside the sqrt, and in fp32. With eps outside (x / (rms + eps)) the output differs
#   for small activations; with bf16 statistics the mean of squares loses precision. nn.RMSNorm
#   with eps=None uses torch.finfo(dtype).eps; Llama uses 1e-5 or 1e-6: always pass it
#   explicitly when matching a checkpoint.
# * SwiGLU (Shazeer, 2020, "GLU Variants Improve Transformer"): a gated linear unit whose gate
#   uses SiLU (Swish). The elementwise product lets the network switch features on and off
#   multiplicatively, and it consistently lowers perplexity at equal parameter count.
#   Gate/up naming: w1 = gate (gets the SiLU), w3 = up, w2 = down (Meta's names). HF Llama
#   calls them gate_proj, up_proj, down_proj. Swapping w1 and w3 loads without error and gives
#   garbage: a classic checkpoint-conversion bug.
# * Why 2/3 * 4d: a GELU MLP with hidden 4d has 2 * 4d * d = 8 d^2 parameters. SwiGLU has three
#   matrices, 3 * h * d; setting h = (2/3) * 4d = 8d/3 gives the same 8 d^2. Rounding up to a
#   multiple of 256 (or 1024) keeps matmul shapes efficient. Llama 2 7B: 11008. Mistral 7B
#   sets 14336 directly; Llama 3 8B gets 14336 from multiplier 1.3 and multiple_of 1024.
# * Complexity: RMSNorm O(dim) per token; SwiGLU 3 * dim * hidden MACs per token, i.e. about
#   6 * dim * hidden FLOPs forward.
# * Follow-ups: "Why no biases?" (they add little and complicate tensor parallelism and
#   quantization; most recent LLMs drop them). "GeGLU?" (same with GELU instead of SiLU; used
#   in Gemma). "Where do the norms go in Llama?" (pre-norm: RMSNorm before attention and before
#   the FFN, plus a final RMSNorm, as in ar04/ar05 with LayerNorm swapped out).
# * Related: ar04 (pre-LN block), ar05 (GPT), ar08 (GQA, the other Llama/Mistral ingredient).
# <<< HIDE
