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

# >>> HIDE
HINTS = [
    "modulate: shift and scale are (B, D); unsqueeze(1) makes them (B, 1, D) so they broadcast over tokens.",
    "Zero-init: nn.init.zeros_(self.modulation.weight) and nn.init.zeros_(self.modulation.bias). Then "
    "every chunk is 0: scale 0 means 'multiply by 1', gate 0 means 'add nothing'.",
    "forward: mods = self.modulation(F.silu(cond)).chunk(6, dim=-1). "
    "h = modulate(self.norm1(x), shift1, scale1); x = x + gate1.unsqueeze(1) * self.attn(h, h, h, "
    "need_weights=False)[0]; same pattern with norm2 / mlp.",
]
# <<< HIDE


def modulate(h: torch.Tensor, shift: torch.Tensor, scale: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return h * (1 + scale.unsqueeze(1)) + shift.unsqueeze(1)  # (B, T, D) with (B, 1, D)
    # <<< SOLUTION


class AdaLNZeroBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, cond_dim: int, mlp_ratio: float = 4.0):
        super().__init__()
        # >>> SOLUTION
        hidden = int(mlp_ratio * d_model)
        self.norm1 = nn.LayerNorm(d_model, elementwise_affine=False, eps=1e-6)
        self.attn = nn.MultiheadAttention(d_model, n_heads, batch_first=True)
        self.norm2 = nn.LayerNorm(d_model, elementwise_affine=False, eps=1e-6)
        self.mlp = nn.Sequential(nn.Linear(d_model, hidden), nn.GELU(approximate="tanh"), nn.Linear(hidden, d_model))
        self.modulation = nn.Linear(cond_dim, 6 * d_model)
        nn.init.zeros_(self.modulation.weight)  # all shifts, scales and gates start at 0
        nn.init.zeros_(self.modulation.bias)
        # === STUB
        # # TODO: create (the tests use these names)
        # #   self.norm1 and self.norm2: each nn.LayerNorm(d_model, elementwise_affine=False, eps=1e-6)
        # #   self.attn = nn.MultiheadAttention(d_model, n_heads, batch_first=True)
        # #   self.mlp  = nn.Sequential(Linear(d_model, H), GELU(approximate="tanh"), Linear(H, d_model)),
        # #               with H = int(mlp_ratio * d_model)
        # #   self.modulation = nn.Linear(cond_dim, 6 * d_model), zero-initialised (weight and bias)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor, cond: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        shift1, scale1, gate1, shift2, scale2, gate2 = self.modulation(F.silu(cond)).chunk(6, dim=-1)  # (B, D) each
        h = modulate(self.norm1(x), shift1, scale1)
        x = x + gate1.unsqueeze(1) * self.attn(h, h, h, need_weights=False)[0]
        h = modulate(self.norm2(x), shift2, scale2)
        x = x + gate2.unsqueeze(1) * self.mlp(h)
        return x
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Identity at init, yet it learns: with the modulation output at 0, both residual branches are
#   multiplied by gate = 0, so the block returns x. The gradient w.r.t. gate1 is Attn(...) (non-zero),
#   so the modulation weights move at the first step; the attention and MLP weights get exactly zero
#   gradient at step 0 (their output is multiplied by 0) and start learning once the gates open.
#   A stack of such blocks starts as the identity map: very stable for deep diffusion / world models.
# * "1 + scale": a zero modulation must mean "leave the normalised features alone". With h * scale a
#   zero-initialised scale would wipe out the features.
# * Why no affine in the LayerNorm: the per-sample shift / scale produced from cond replace the learned
#   gamma / beta (they would be redundant). This is FiLM (Perez et al., 2018) applied after a norm.
# * DiT compared in-context conditioning (cond as extra tokens), cross-attention, adaLN and adaLN-Zero;
#   adaLN-Zero gave the best FID at the lowest extra compute. Cost: 6 * D * C parameters per block,
#   a sizeable fraction for large D; PixArt-alpha shares one modulation MLP across blocks (adaLN-single).
# * Pitfalls: chunk order (shift, scale, gate) x (attn, mlp) must be consistent; forgetting SiLU on the
#   conditioning; broadcasting (B, D) against (B, T, D) without the token axis (a shape error when B != T,
#   silent nonsense when B == T); zero-initialising the attention / MLP instead of the modulation.
# * Follow-ups an interviewer may ask:
#   - Per-timestep conditioning (one action per frame)? cond becomes (B, T, C) and the chunks (B, T, D):
#     skip the unsqueeze. A world-model predictor typically adds a causal mask over time steps.
#   - What does DiT feed as cond? The sum of the timestep embedding (sinusoidal + MLP) and the class
#     embedding. In an action-conditioned predictor, an embedding of the action (sequence).
#   - How does the final layer look? adaLN (shift, scale only) then a zero-initialised Linear projection,
#     so the whole network outputs 0 at init.
# * Related: ar04 (pre-LN block), ar15 (DDPM), wm08 (LeWM training step).
# <<< HIDE
