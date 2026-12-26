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


class MultiHeadAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, bias: bool = True):
        super().__init__()
        # TODO: check that d_model % n_heads == 0; store self.n_heads and self.d_head;
        #       create self.q_proj, k_proj, v_proj, out_proj = nn.Linear(d_model, d_model, bias=bias)
        raise NotImplementedError

    def forward(
        self, x: torch.Tensor, context: torch.Tensor | None = None, mask: torch.Tensor | None = None
    ) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
