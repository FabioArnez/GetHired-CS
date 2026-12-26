"""ar09 · KV Cache for Incremental Decoding  (hard · 40 min)

Skills: stateful inference, offset causal masks, memory estimates        Similar: every LLM inference stack
Why it matters: autoregressive generation without a cache recomputes every past key and value
at every step (quadratic work per token). Every inference stack caches K and V instead, and
"add a KV cache to this attention layer" is a common live-coding follow-up at LLM labs. The
bugs are subtle (a wrong causal mask during chunked prefill still produces plausible text),
so the test is exact equivalence with the full-sequence forward.

Problem
-------
Implement `CachedSelfAttention(d_model, n_heads)`: causal multi-head self-attention with
bias-free projections `q_proj`, `k_proj`, `v_proj`, `out_proj` (each
nn.Linear(d_model, d_model, bias=False); keep the names), and

    forward(x, cache=None) -> (out, new_cache)

  * x: (B, T_new, d_model), the NEW tokens only. They sit at absolute positions
    T_past, ..., T_past + T_new - 1, where T_past is the number of cached tokens (0 if
    cache is None).
  * cache: None, or a tuple (k_past, v_past), each (B, n_heads, T_past, d_head): the keys and
    values of all earlier tokens, exactly as a previous call returned them.
  * new_cache: a tuple (k_all, v_all), each (B, n_heads, T_past + T_new, d_head): the old
    entries followed by the new ones. Do not modify the input cache in place (the same cache
    may be reused for several continuations, e.g. in beam search).
  * out: (B, T_new, d_model). A new token at absolute position p attends to every token at
    positions <= p (all cached tokens and the new ones up to itself).

Guarantee to test against: for any split of a sequence into chunks (a prefill of any length,
then single tokens or chunks), feeding the chunks one call at a time, threading the cache
through, gives exactly the outputs of one call on the whole sequence.

Also implement `kv_cache_bytes(n_layers, n_kv_heads, head_dim, seq_len, batch_size=1,
bytes_per_elem=2) -> int`: the memory of a full KV cache (K and V, every layer).

Examples
--------
    attn = CachedSelfAttention(32, 4)
    out_full, _ = attn(x)                          # x: (1, 6, 32), cache=None: plain causal attention
    o1, c = attn(x[:, :4])                         # prefill 4 tokens; c[0].shape == (1, 4, 4, 8)
    o2, c = attn(x[:, 4:5], c)                     # one token; c[0].shape == (1, 4, 5, 8)
    o3, c = attn(x[:, 5:6], c)
    torch.cat([o1, o2, o3], dim=1)  ==  out_full   (up to float error)
    kv_cache_bytes(32, 32, 128, 4096)  ->  2147483648     (Llama-2-7B-like, fp16: 2 GiB)

Shapes
------
    q (B, H, T_new, Dh)    k, v (B, H, T_past + T_new, Dh) after torch.cat on dim 2
    scores / mask (T_new, T_past + T_new): new token i may see key j iff j <= T_past + i

Aim for
-------
Say why F.scaled_dot_product_attention(..., is_causal=True) is WRONG here as soon as a cache
is present (it aligns the triangle at the top-left: for one new token it lets it see only the
first key).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class CachedSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int):
        super().__init__()
        # TODO: store n_heads and d_head; create q_proj, k_proj, v_proj, out_proj
        #       (nn.Linear(d_model, d_model, bias=False))
        raise NotImplementedError

    def forward(
        self, x: torch.Tensor, cache: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor]]:
        # TODO: your code here
        raise NotImplementedError


def kv_cache_bytes(
    n_layers: int, n_kv_heads: int, head_dim: int, seq_len: int, batch_size: int = 1, bytes_per_elem: int = 2
) -> int:
    # TODO: your code here
    raise NotImplementedError
