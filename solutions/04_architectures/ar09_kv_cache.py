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

# >>> HIDE
HINTS = [
    "Hint 1: project only the new tokens: q, k, v (B, H, T_new, Dh). If there is a cache, prepend it: "
    "k = torch.cat([k_past, k], dim=2), same for v. Return (k, v) as the new cache.",
    "Hint 2: the mask is (T_new, S) with S = T_past + T_new. Query i is at absolute position T_past + i, "
    "so it may see key j iff j <= T_past + i: a lower triangle shifted right by T_past "
    "(bottom-right aligned).",
    "Hint 3: torch.ones(T_new, S, dtype=torch.bool).tril(diagonal=T_past) builds it; pass it as attn_mask "
    "(True = attend) to F.scaled_dot_product_attention, or use it with masked_fill in your own attention.",
    "Hint 4: kv_cache_bytes = 2 (K and V) * n_layers * n_kv_heads * head_dim * seq_len * batch_size * bytes_per_elem.",
]
# <<< HIDE


class CachedSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int):
        super().__init__()
        # >>> SOLUTION
        assert d_model % n_heads == 0, "d_model must be divisible by n_heads"
        self.n_heads, self.d_head = n_heads, d_model // n_heads
        self.q_proj = nn.Linear(d_model, d_model, bias=False)
        self.k_proj = nn.Linear(d_model, d_model, bias=False)
        self.v_proj = nn.Linear(d_model, d_model, bias=False)
        self.out_proj = nn.Linear(d_model, d_model, bias=False)
        # === STUB
        # # TODO: store n_heads and d_head; create q_proj, k_proj, v_proj, out_proj
        # #       (nn.Linear(d_model, d_model, bias=False))
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(
        self, x: torch.Tensor, cache: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor]]:
        # >>> SOLUTION
        B, T_new, D = x.shape
        H, Dh = self.n_heads, self.d_head
        q = self.q_proj(x).view(B, T_new, H, Dh).transpose(1, 2)  # (B, H, T_new, Dh)
        k = self.k_proj(x).view(B, T_new, H, Dh).transpose(1, 2)
        v = self.v_proj(x).view(B, T_new, H, Dh).transpose(1, 2)

        if cache is not None:
            k_past, v_past = cache
            k = torch.cat([k_past, k], dim=2)  # new tensors: the caller's cache is untouched
            v = torch.cat([v_past, v], dim=2)
        S = k.shape[2]
        T_past = S - T_new

        # Bottom-right aligned causal mask: new token i (absolute position T_past + i) sees keys j <= T_past + i.
        mask = torch.ones(T_new, S, dtype=torch.bool, device=x.device).tril(diagonal=T_past)
        out = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)  # (B, H, T_new, Dh)
        out = self.out_proj(out.transpose(1, 2).reshape(B, T_new, D))
        return out, (k, v)
        # <<< SOLUTION


def kv_cache_bytes(
    n_layers: int, n_kv_heads: int, head_dim: int, seq_len: int, batch_size: int = 1, bytes_per_elem: int = 2
) -> int:
    # >>> SOLUTION
    # 2 tensors (K and V) per layer, each (batch, n_kv_heads, seq_len, head_dim).
    return 2 * n_layers * n_kv_heads * head_dim * seq_len * batch_size * bytes_per_elem
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: without a cache, generating token t reruns attention over all t tokens: O(t^2 d)
#   work per step, O(T^3 d) for a whole generation (plus re-running every MLP). With the cache,
#   step t projects one token and attends over t keys: O(t d), so O(T^2 d) in total. The price
#   is memory that grows linearly with context and batch.
# * KV-cache size = 2 * n_layers * n_kv_heads * head_dim * seq_len * batch * bytes_per_elem.
#   Worked example, a Llama-2-7B-like model (32 layers, 32 KV heads, head_dim 128, fp16):
#   per token 2 * 32 * 32 * 128 * 2 B = 512 KiB; at 4096 tokens 2 GiB per sequence; a batch of
#   32 such sequences needs 64 GiB, several times the 13.5 GB of fp16 weights. Mistral 7B uses
#   GQA with 8 KV heads (ar08): 128 KiB per token, 4x less, and its sliding window (4096) caps
#   the cache length. Other levers: MQA/GQA/MLA, int8/fp8 KV quantization, paged allocation
#   (vLLM's PagedAttention avoids fragmentation), evicting or compressing old tokens.
# * The mask trap: F.scaled_dot_product_attention(is_causal=True) builds tril on a (T_new, S)
#   matrix aligned at the TOP-LEFT. For a single decode step (T_new = 1) that allows only key 0;
#   for chunked prefill it hides most of the cache. With T_new = 1 no mask is needed at all
#   (the new token may see everything), which is why many decode loops pass no mask; chunked
#   prefill and speculative decoding (several new tokens) need the bottom-right mask.
# * Real implementations preallocate a (B, H, T_max, Dh) buffer and write into slot
#   positions instead of torch.cat (cat reallocates and copies the whole cache every step,
#   O(T) per token). That is an in-place update, so beam search then needs explicit copies or
#   index-select on the batch dimension ("reorder_cache").
# * Positions: with RoPE (ar06) you must rotate the new q and k at positions T_past..T_past+T_new-1
#   and cache the ROTATED keys; with learned absolute positions (ar05) you add pos_emb at those
#   offsets. Forgetting the offset is the most common KV-cache bug after the mask.
# * Batched generation with different prompt lengths: left-pad so that the new tokens line up,
#   and combine a key padding mask with the causal mask (ar03).
# * Follow-ups: "Why cache K and V but not Q?" (a past query is never used again: only the
#   newest token asks questions). "Prefill vs decode?" (prefill is compute bound, one big
#   matmul over the prompt; decode is memory-bandwidth bound: each step reads all weights and
#   the whole cache for one token per sequence). "Why is the output identical up to float
#   error only?" (different reduction orders in batched vs incremental matmuls).
# * Related: ar01 (is_causal alignment), ar03 (masks), ar06 (RoPE offsets), ar08 (GQA),
#   ar10 (decoding strategies).
# <<< HIDE
