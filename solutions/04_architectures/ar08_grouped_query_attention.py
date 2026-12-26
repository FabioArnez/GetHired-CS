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

# >>> HIDE
HINTS = [
    "Hint 1: project as usual but reshape k and v with n_kv_heads instead of n_heads: "
    "k = self.k_proj(x).view(B, T, KV, Dh).transpose(1, 2) -> (B, KV, T, Dh).",
    "Hint 2: before attention, give every query head its KV head: "
    "k = k.repeat_interleave(n_rep, dim=1), same for v -> (B, H, T, Dh). repeat (tiling) would pair "
    "query head h with KV head h % KV instead: wrong grouping.",
    "Hint 3: from there it is standard MHA: F.scaled_dot_product_attention(q, k, v, is_causal=causal), "
    "transpose(1, 2).reshape(B, T, H * Dh), out_proj.",
]
# <<< HIDE


class GroupedQueryAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, n_kv_heads: int, bias: bool = False):
        super().__init__()
        # >>> SOLUTION
        if d_model % n_heads or n_heads % n_kv_heads:
            raise ValueError("need d_model % n_heads == 0 and n_heads % n_kv_heads == 0")
        self.n_heads, self.n_kv_heads = n_heads, n_kv_heads
        self.d_head = d_model // n_heads
        self.n_rep = n_heads // n_kv_heads  # query heads per KV head
        self.q_proj = nn.Linear(d_model, n_heads * self.d_head, bias=bias)
        self.k_proj = nn.Linear(d_model, n_kv_heads * self.d_head, bias=bias)
        self.v_proj = nn.Linear(d_model, n_kv_heads * self.d_head, bias=bias)
        self.out_proj = nn.Linear(n_heads * self.d_head, d_model, bias=bias)
        # === STUB
        # # TODO: check divisibility; store n_heads, n_kv_heads, d_head, n_rep;
        # #       create q_proj, k_proj, v_proj, out_proj with the shapes in the docstring
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor, causal: bool = False) -> torch.Tensor:
        # >>> SOLUTION
        B, T, _ = x.shape
        H, KV, Dh = self.n_heads, self.n_kv_heads, self.d_head
        q = self.q_proj(x).view(B, T, H, Dh).transpose(1, 2)  # (B, H, T, Dh)
        k = self.k_proj(x).view(B, T, KV, Dh).transpose(1, 2)  # (B, KV, T, Dh): this is what a KV cache stores
        v = self.v_proj(x).view(B, T, KV, Dh).transpose(1, 2)
        # Query head h reads KV head h // n_rep: [k0, k0, k1, k1, ...], not [k0, k1, k0, k1, ...].
        k = k.repeat_interleave(self.n_rep, dim=1)  # (B, H, T, Dh)
        v = v.repeat_interleave(self.n_rep, dim=1)
        out = F.scaled_dot_product_attention(q, k, v, is_causal=causal)  # (B, H, T, Dh)
        return self.out_proj(out.transpose(1, 2).reshape(B, T, H * Dh))
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * What GQA saves: the KV cache holds n_kv_heads heads instead of n_heads, so it is
#   n_heads / n_kv_heads times smaller. Mistral 7B: 32 query heads, 8 KV heads, 4x smaller;
#   Llama 2 70B: 64 / 8 = 8x. Decoding one token is memory-bandwidth bound (read every weight
#   and the whole KV cache to do a few FLOPs), so a smaller cache means faster decoding and
#   bigger batches / longer contexts on the same GPU.
# * Parameters (bias=False): q and out are d^2 each; k and v are d * (KV * Dh) each, i.e.
#   d^2 * KV / H. Total 2 d^2 + 2 d^2 * KV / H. Training FLOPs barely change: the saving is in
#   inference memory, not compute.
# * Quality: MQA (KV = 1, Shazeer 2019) saves the most but can lose quality and train less
#   stably; GQA with a few KV heads recovers nearly MHA quality (Ainslie et al., 2023, who also
#   convert MHA checkpoints to GQA by mean-pooling the K/V heads of each group and "uptraining").
# * repeat_interleave vs repeat: interleave gives [k0, k0, k1, k1] (group = consecutive query
#   heads), repeat gives [k0, k1, k0, k1]. Both are valid models if trained from scratch, but
#   only one matches a given checkpoint. Efficient kernels do not materialise the repeated
#   tensor at all: they reshape q to (B, KV, n_rep, T, Dh) and broadcast k, v over n_rep (or
#   use SDPA's enable_gqa / FlashAttention's native GQA support).
# * With RoPE (ar06): rotate q (H heads) and k (KV heads) before repeating; the cache stores
#   the rotated KV heads.
# * Follow-ups: "Tensor parallelism with 8 KV heads on 16 GPUs?" (KV heads must be replicated
#   across ranks since you cannot split a head). "Multi-head latent attention (DeepSeek-V2)?"
#   (cache one low-rank latent per token and up-project to K and V: an even smaller cache).
#   "Cross-layer KV sharing?" (reuse K/V from an earlier layer: saves along the depth axis).
# * Related: ar02 (MHA), ar06 (RoPE), ar09 (KV cache and its size formula).
# <<< HIDE
