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

# >>> HIDE
HINTS = [
    "Hint 1: write Block.forward first: two lines, each 'x = x + sublayer(norm(x))'. The residual "
    "stream x itself is never normalised inside the block.",
    "Hint 2: q, k, v = self.qkv(x).split(D, dim=-1); then each .view(B, T, H, Dh).transpose(1, 2) "
    "to get (B, H, T, Dh).",
    "Hint 3: out = F.scaled_dot_product_attention(q, k, v, is_causal=self.causal); merge heads with "
    "out.transpose(1, 2).reshape(B, T, D) and apply out_proj.",
]
# <<< HIDE


class SelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, causal: bool = False):
        super().__init__()
        # >>> SOLUTION
        assert d_model % n_heads == 0, "d_model must be divisible by n_heads"
        self.n_heads, self.d_head, self.causal = n_heads, d_model // n_heads, causal
        self.qkv = nn.Linear(d_model, 3 * d_model)  # rows: [W_q; W_k; W_v]
        self.out_proj = nn.Linear(d_model, d_model)
        # === STUB
        # # TODO: assert d_model % n_heads == 0; store n_heads, d_head, causal;
        # #       self.qkv = nn.Linear(d_model, 3 * d_model); self.out_proj = nn.Linear(d_model, d_model)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        B, T, D = x.shape
        H, Dh = self.n_heads, self.d_head
        q, k, v = self.qkv(x).split(D, dim=-1)  # 3 x (B, T, D)
        q, k, v = (t.view(B, T, H, Dh).transpose(1, 2) for t in (q, k, v))  # (B, H, T, Dh)
        out = F.scaled_dot_product_attention(q, k, v, is_causal=self.causal)  # (B, H, T, Dh)
        out = out.transpose(1, 2).reshape(B, T, D)  # merge heads
        return self.out_proj(out)
        # <<< SOLUTION


class MLP(nn.Module):
    def __init__(self, d_model: int, hidden: int):
        super().__init__()
        # >>> SOLUTION
        self.fc1 = nn.Linear(d_model, hidden)
        self.act = nn.GELU()  # exact (erf) GELU
        self.fc2 = nn.Linear(hidden, d_model)
        # === STUB
        # # TODO: self.fc1 = nn.Linear(d_model, hidden); self.fc2 = nn.Linear(hidden, d_model)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return self.fc2(self.act(self.fc1(x)))
        # <<< SOLUTION


class Block(nn.Module):
    def __init__(self, d_model: int, n_heads: int, mlp_ratio: int = 4, causal: bool = False):
        super().__init__()
        # >>> SOLUTION
        self.ln1 = nn.LayerNorm(d_model)
        self.attn = SelfAttention(d_model, n_heads, causal=causal)
        self.ln2 = nn.LayerNorm(d_model)
        self.mlp = MLP(d_model, mlp_ratio * d_model)
        # === STUB
        # # TODO: self.ln1, self.attn, self.ln2, self.mlp (see the docstring)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        x = x + self.attn(self.ln1(x))  # the residual stream is never normalised in place
        x = x + self.mlp(self.ln2(x))
        return x
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Parameter count (mlp_ratio = 4, with biases):
#     qkv 3d^2 + 3d, out_proj d^2 + d, fc1 4d^2 + 4d, fc2 4d^2 + d, two LayerNorms 2 * 2d
#     total = 12 d^2 + 13 d  ->  "a GPT layer is 12 d^2 parameters" (4 d^2 attention, 8 d^2 MLP).
# * FLOPs per token (forward) ~ 2 * 12 d^2 for the matmuls + 4 T d for q k^T and weights @ v
#   (the attention part dominates only when T > ~6 d).
# * Pre-LN vs post-LN. The original Transformer is post-LN: x = LN(x + sublayer(x)). Every
#   residual path then goes through a LayerNorm, so the gradient reaching early layers is
#   repeatedly rescaled; at initialisation the gradients near the output are large and training
#   needs a careful learning-rate warm-up or it diverges (Xiong et al., 2020, "On Layer
#   Normalization in the Transformer Architecture"). Pre-LN keeps an un-normalised identity
#   path from input to output (x + f(LN(x))), so gradients flow straight through the residual
#   stream, deep stacks train with little or no warm-up, and a final LayerNorm is needed before
#   the LM head (ar05). Costs of pre-LN: the residual stream's norm grows with depth and later
#   layers contribute relatively less; post-LN can reach slightly better quality when it
#   trains. Variants: DeepNorm (scaled residual for post-LN), sandwich-LN, QK-norm (normalise
#   q and k to stop attention logits exploding), RMSNorm instead of LayerNorm (ar07).
# * The "zero the output projections -> identity" test is a useful debugging trick and also
#   an init strategy: zero- or small-initialising the last layer of each residual branch
#   (AdaLN-Zero in DiT, ar16; GPT-2's init std 0.02 / sqrt(2 * n_layers) for out_proj and fc2)
#   makes a deep network start close to the identity.
# * Common bugs: normalising the residual stream (x = ln1(x); x = x + attn(x)) which silently
#   gives a different model; using one LayerNorm for both sub-layers; splitting qkv per head
#   in the wrong order (the (3, H, Dh) vs (H, 3, Dh) layout: loading weights from another
#   codebase fails silently); view instead of reshape after transpose.
# * Follow-ups: "Where does dropout go?" (after attention weights, after out_proj and after
#   fc2, before the residual add). "Why GELU and not ReLU?" (smooth, non-zero gradient for
#   negative inputs; Llama-style models use SwiGLU, ar07). "Parallel block?" (GPT-J/PaLM:
#   x + attn(LN(x)) + mlp(LN(x)), one LayerNorm, the two matmuls can be fused).
# * Related: ar02 (attention), ar05 (stack these into a GPT), ar07 (RMSNorm, SwiGLU).
# <<< HIDE
