"""ar08 · Grouped-Query Attention  (medium · 30 min)

Skills: head bookkeeping, repeat_interleave, memory/bandwidth reasoning   Similar: Ainslie et al. (2023), Mistral 7B
Why it matters: GQA is how Llama 2 70B, Llama 3, Mistral and most recent LLMs shrink the KV
cache. Implementing it tests careful head indexing (which query head reads which KV head),
and the follow-up questions test inference reasoning: memory per token, bandwidth-bound
decoding, and how MHA and multi-query attention are the two extremes of the same module.

Problem
-------
Implement `GroupedQueryAttention(d_model, n_heads, n_kv_heads, bias=False)`:

  * d_head = d_model // n_heads. Require d_model % n_heads == 0 and
    n_heads % n_kv_heads == 0 (raise AssertionError or ValueError otherwise).
    Store `n_heads` and `n_kv_heads` as attributes (the tests read them).
  * Projections (keep the names, the tests load weights into them):
      q_proj:   nn.Linear(d_model, n_heads * d_head,    bias=bias)
      k_proj:   nn.Linear(d_model, n_kv_heads * d_head, bias=bias)
      v_proj:   nn.Linear(d_model, n_kv_heads * d_head, bias=bias)
      out_proj: nn.Linear(n_heads * d_head, d_model,    bias=bias)
    Within each projection's output, head h occupies columns h*d_head:(h+1)*d_head.
  * Grouping: query heads are split into n_kv_heads consecutive groups of
    n_rep = n_heads // n_kv_heads heads. Query head h uses KV head h // n_rep
    (e.g. 8 query heads, 2 KV heads: query heads 0-3 read KV head 0, heads 4-7 read KV head 1).
    This is what torch.repeat_interleave(k, n_rep, dim=1) gives, and what Llama does.
  * `forward(x, causal=False) -> (B, T, d_model)`. You may use F.scaled_dot_product_attention
    for the attention itself, but expand the KV heads yourself (do not pass enable_gqa=True).

Special cases: n_kv_heads == n_heads is ordinary multi-head attention; n_kv_heads == 1 is
multi-query attention (MQA: all query heads share one K and one V).

Shapes
------
    x (B, T, D) -> q (B, H, T, Dh)          k, v (B, KV, T, Dh)
    repeat_interleave(n_rep, dim=1)  ->  k, v (B, H, T, Dh)
    attention -> (B, H, T, Dh) -> (B, T, H*Dh) -> out_proj -> (B, T, D)

Aim for
-------
No loops over heads. Be ready to state the KV-cache saving (n_heads / n_kv_heads) and the
parameter count: 2 d^2 + 2 d^2 * n_kv_heads / n_heads (bias=False).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class GroupedQueryAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, n_kv_heads: int, bias: bool = False):
        super().__init__()
        # TODO: check divisibility; store n_heads, n_kv_heads, d_head, n_rep;
        #       create q_proj, k_proj, v_proj, out_proj with the shapes in the docstring
        raise NotImplementedError

    def forward(self, x: torch.Tensor, causal: bool = False) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
