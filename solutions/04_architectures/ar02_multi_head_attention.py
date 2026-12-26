"""ar02 · Multi-Head Attention  (medium · 30 min)

Skills: nn.Module, reshape/transpose for heads, masking            Similar: every LLM round
Why it matters: the most common "implement it live" question in LLM and world-model labs.
Interviewers watch your shape bookkeeping: say the shape of every tensor out loud.

Problem
-------
Implement `MultiHeadAttention(d_model, n_heads, bias=True)`:

  * Projections `q_proj`, `k_proj`, `v_proj`, `out_proj`, each `nn.Linear(d_model, d_model, bias=bias)`
    (keep these attribute names: the tests load weights into them).
  * `forward(x, context=None, mask=None) -> (B, T, d_model)`
      - x: (B, T, d_model) queries come from x.
      - context: (B, S, d_model) keys/values come from here (cross-attention);
        if None, from x (self-attention, S = T).
      - mask: optional bool tensor broadcastable to (B, n_heads, T, S);
        True means "may attend", False means "blocked".
  * Split d_model into n_heads heads of size d_head = d_model // n_heads, compute
    softmax(Q K^T / sqrt(d_head)) V per head, merge heads, apply out_proj.
  * Do NOT call F.scaled_dot_product_attention or nn.MultiheadAttention (the tests compare
    against them).

Shapes
------
    x (B, T, D) -> q (B, H, T, Dh)     context (B, S, D) -> k, v (B, H, S, Dh)
    scores (B, H, T, S) -> weights (B, H, T, S) -> out (B, H, T, Dh) -> (B, T, D)

Aim for
-------
No Python loops over heads or batch. Assert d_model % n_heads == 0.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "Project first: q = self.q_proj(x) is (B, T, D). Then view it as (B, T, H, Dh) and transpose(1, 2) "
    "to get (B, H, T, Dh).",
    "scores = q @ k.transpose(-2, -1) / math.sqrt(Dh) has shape (B, H, T, S).",
    "Blocked positions: scores.masked_fill(~mask, float('-inf')) BEFORE the softmax over the last dim.",
    "Merge heads with out.transpose(1, 2).reshape(B, T, D) — reshape, not view, because transpose makes "
    "the tensor non-contiguous.",
]
# <<< HIDE


class MultiHeadAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, bias: bool = True):
        super().__init__()
        # >>> SOLUTION
        assert d_model % n_heads == 0, "d_model must be divisible by n_heads"
        self.d_model, self.n_heads, self.d_head = d_model, n_heads, d_model // n_heads
        self.q_proj = nn.Linear(d_model, d_model, bias=bias)
        self.k_proj = nn.Linear(d_model, d_model, bias=bias)
        self.v_proj = nn.Linear(d_model, d_model, bias=bias)
        self.out_proj = nn.Linear(d_model, d_model, bias=bias)
        # === STUB
        # # TODO: check that d_model % n_heads == 0; store self.n_heads and self.d_head;
        # #       create self.q_proj, k_proj, v_proj, out_proj = nn.Linear(d_model, d_model, bias=bias)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(
        self, x: torch.Tensor, context: torch.Tensor | None = None, mask: torch.Tensor | None = None
    ) -> torch.Tensor:
        # >>> SOLUTION
        B, T, D = x.shape
        ctx = x if context is None else context
        S = ctx.shape[1]
        H, Dh = self.n_heads, self.d_head

        q = self.q_proj(x).view(B, T, H, Dh).transpose(1, 2)  # (B, H, T, Dh)
        k = self.k_proj(ctx).view(B, S, H, Dh).transpose(1, 2)  # (B, H, S, Dh)
        v = self.v_proj(ctx).view(B, S, H, Dh).transpose(1, 2)  # (B, H, S, Dh)

        scores = q @ k.transpose(-2, -1) / math.sqrt(Dh)  # (B, H, T, S)
        if mask is not None:
            scores = scores.masked_fill(~mask, float("-inf"))
        weights = scores.softmax(dim=-1)  # rows sum to 1 over the S keys
        out = weights @ v  # (B, H, T, Dh)
        out = out.transpose(1, 2).reshape(B, T, D)  # merge heads
        return self.out_proj(out)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why sqrt(d_head): if q and k have i.i.d. unit-variance entries, q.k has variance d_head;
#   dividing by sqrt(d_head) keeps the logits O(1) so the softmax does not saturate early.
# * A fully masked row gives softmax over all -inf = nan. Real code guards it (e.g. always
#   let a token attend to itself, or use a large negative number instead of -inf).
# * Cost: O(B * H * T * S * Dh) time and O(B * H * T * S) memory for the weights; this memory
#   is what FlashAttention avoids by tiling and recomputing.
# * Follow-ups: causal mask (ar03), KV cache (ar09), grouped-query attention (ar08), RoPE (ar06).
# <<< HIDE
