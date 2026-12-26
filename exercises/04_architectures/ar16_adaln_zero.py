"""ar16 · AdaLN-Zero Conditioning  (medium · 25 min)

Skills: conditioning by modulation, zero-init residual gates    Similar: DiT (Peebles & Xie, 2023)
Why it matters: adaptive LayerNorm with zero-initialised gates is how DiT injects the diffusion step and
class, and how DiT-style world-model predictors (e.g. LeWorldModel's action-conditioned predictor) inject
actions. Expect to write the block, then explain why it is the identity at init and why it still learns.

Problem
-------
Implement `modulate(h, shift, scale) -> h * (1 + scale) + shift`, with h: (B, T, D) and shift, scale:
(B, D) broadcast over the T tokens.

Implement `AdaLNZeroBlock(d_model, n_heads, cond_dim, mlp_ratio=4.0)` with these attributes (the tests
use the names):
  * `norm1`, `norm2`: nn.LayerNorm(d_model, elementwise_affine=False, eps=1e-6) (no learnable affine:
    the conditioning provides the scale and shift instead)
  * `attn`: nn.MultiheadAttention(d_model, n_heads, batch_first=True) (self-attention, no mask)
  * `mlp`: nn.Sequential(nn.Linear(d_model, H), nn.GELU(approximate="tanh"), nn.Linear(H, d_model)),
    H = int(mlp_ratio * d_model)
  * `modulation`: nn.Linear(cond_dim, 6 * d_model), with weight AND bias initialised to zero.

`forward(x, cond) -> (B, T, d_model)`, with x: (B, T, d_model) and cond: (B, cond_dim):

    shift1, scale1, gate1, shift2, scale2, gate2 = modulation(SiLU(cond)) split into 6 chunks of d_model
    x = x + gate1 * Attn( modulate(norm1(x), shift1, scale1) )
    x = x + gate2 * MLP ( modulate(norm2(x), shift2, scale2) )

(every (B, d_model) chunk broadcasts over the T tokens). Because the modulation layer starts at zero,
all gates are 0 and the block is exactly the identity at initialisation, yet the modulation weights
still receive a gradient.

Examples
--------
    block = AdaLNZeroBlock(d_model=32, n_heads=4, cond_dim=8)
    x, c = torch.randn(2, 5, 32), torch.randn(2, 8)
    block(x, c)            -> equal to x (at init)
    modulate(h, torch.zeros(2, 32), torch.zeros(2, 32))  -> h

Shapes
------
    cond (B, C) -> SiLU -> Linear -> (B, 6D) -> chunk(6, dim=-1) -> six (B, D) -> [:, None, :] (B, 1, D)
    x (B, T, D) -> norm -> modulate -> attn / mlp (B, T, D) -> * gate (B, 1, D) -> + residual

Aim for
-------
Explain in one sentence why "1 + scale" (not "scale") and why the gates make zero-init safe.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def modulate(h: torch.Tensor, shift: torch.Tensor, scale: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


class AdaLNZeroBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, cond_dim: int, mlp_ratio: float = 4.0):
        super().__init__()
        # TODO: create (the tests use these names)
        #   self.norm1 and self.norm2: each nn.LayerNorm(d_model, elementwise_affine=False, eps=1e-6)
        #   self.attn = nn.MultiheadAttention(d_model, n_heads, batch_first=True)
        #   self.mlp  = nn.Sequential(Linear(d_model, H), GELU(approximate="tanh"), Linear(H, d_model)),
        #               with H = int(mlp_ratio * d_model)
        #   self.modulation = nn.Linear(cond_dim, 6 * d_model), zero-initialised (weight and bias)
        raise NotImplementedError

    def forward(self, x: torch.Tensor, cond: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
