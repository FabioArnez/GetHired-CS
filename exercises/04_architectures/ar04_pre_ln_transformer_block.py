"""ar04 · Pre-LN Transformer Block  (medium · 30 min)

Skills: nn.Module composition, residual wiring, fused QKV projection    Similar: GPT-2 / nanoGPT Block
Why it matters: "write a transformer block" is the standard next step after attention in LLM
and world-model interviews. The attention maths is assumed; what is being checked is the
wiring (where the norms and residuals go), parameter bookkeeping, and whether you can explain
why modern models put the LayerNorm before each sub-layer.

Problem
-------
Implement three modules (keep the attribute names: the tests copy weights into them).

  * `SelfAttention(d_model, n_heads, causal=False)`
      - `qkv = nn.Linear(d_model, 3 * d_model)`: ONE fused projection. Its output splits into
        q, k, v in that order (each d_model wide), and each of those into n_heads heads of size
        d_head = d_model // n_heads (head h = columns h*d_head:(h+1)*d_head). This is exactly
        the layout of nn.MultiheadAttention's in_proj_weight.
      - `out_proj = nn.Linear(d_model, d_model)`; store `n_heads` as an attribute.
      - `forward(x)`: (B, T, d_model) -> (B, T, d_model); causal if `causal` is True.
        You may use F.scaled_dot_product_attention for the attention itself.
  * `MLP(d_model, hidden)`: `fc1 = nn.Linear(d_model, hidden)`, exact GELU
    (nn.GELU() / F.gelu, not the tanh approximation), `fc2 = nn.Linear(hidden, d_model)`.
  * `Block(d_model, n_heads, mlp_ratio=4, causal=False)`: attributes `ln1`, `attn`, `ln2`,
    `mlp` (nn.LayerNorm(d_model), SelfAttention, nn.LayerNorm(d_model),
    MLP(d_model, mlp_ratio * d_model)). Pre-LN wiring:

        x = x + attn(ln1(x))
        x = x + mlp(ln2(x))

Assert d_model % n_heads == 0. All linear layers have biases.

Shapes
------
    x (B, T, D) -> qkv(x) (B, T, 3D) -> q, k, v (B, T, D) each -> (B, H, T, Dh) each
    attention -> (B, H, T, Dh) -> (B, T, D) -> out_proj -> (B, T, D)
    MLP: (B, T, D) -> (B, T, 4D) -> (B, T, D)

Aim for
-------
Short forward methods you could write on a whiteboard. Know the parameter count of a block
(12 d^2 + 13 d for mlp_ratio = 4) and say where each term comes from.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class SelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, causal: bool = False):
        super().__init__()
        # TODO: assert d_model % n_heads == 0; store n_heads, d_head, causal;
        #       self.qkv = nn.Linear(d_model, 3 * d_model); self.out_proj = nn.Linear(d_model, d_model)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class MLP(nn.Module):
    def __init__(self, d_model: int, hidden: int):
        super().__init__()
        # TODO: self.fc1 = nn.Linear(d_model, hidden); self.fc2 = nn.Linear(hidden, d_model)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class Block(nn.Module):
    def __init__(self, d_model: int, n_heads: int, mlp_ratio: int = 4, causal: bool = False):
        super().__init__()
        # TODO: self.ln1, self.attn, self.ln2, self.mlp (see the docstring)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
