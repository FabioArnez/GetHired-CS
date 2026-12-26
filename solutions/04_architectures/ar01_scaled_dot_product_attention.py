"""ar01 · Scaled Dot-Product Attention  (easy · 15 min)

Skills: batched matmul, broadcasting, boolean masks, softmax      Similar: "Attention Is All You Need", eq. 1
Why it matters: the atom every transformer question is built from. Interviewers use it as a
warm-up and listen for three things: the shape of each tensor, why we divide by sqrt(Dh),
and what a mask does (and which way round its booleans go).

Problem
-------
Implement `attention(q, k, v, mask=None, is_causal=False) -> (out, weights)`:

    weights = softmax(q @ k^T / sqrt(Dh))      (softmax over the keys, i.e. the last dim)
    out     = weights @ v

  * q: (..., T, Dh) queries; k: (..., S, Dh) keys; v: (..., S, Dv) values. The leading
    dims `...` (batch, heads, ...) are arbitrary and must broadcast. Dv may differ from Dh.
  * mask: optional bool tensor broadcastable to (..., T, S). True = "query may attend to this
    key", False = blocked. This is the convention of F.scaled_dot_product_attention's bool
    attn_mask, and of this whole track. (nn.MultiheadAttention's attn_mask is the OPPOSITE:
    True = blocked.)
  * is_causal=True: query i may only attend to keys j <= i (the lower triangle of a (T, S)
    matrix, aligned at the top-left, as PyTorch does). If `mask` is also given, a key must be
    allowed by both.
  * A query row whose keys are ALL blocked must give zeros in `weights` and in `out`
    (not nan). F.scaled_dot_product_attention does the same.
  * Return `out` (..., T, Dv) and `weights` (..., T, S). Do not call
    F.scaled_dot_product_attention (the tests compare against it).

Examples
--------
    q = torch.zeros(1, 2, 4)                     # zero queries -> all scores equal
    k = torch.randn(1, 3, 4); v = torch.arange(6.).view(1, 3, 2)
    out, w = attention(q, k, v)
    w    -> every entry 1/3 (uniform over the 3 keys)
    out  -> [[[2., 3.], [2., 3.]]]               # the mean of the value rows

Shapes
------
    q (..., T, Dh)   k (..., S, Dh)   v (..., S, Dv)
    scores = q @ k.transpose(-2, -1)  -> (..., T, S)
    weights (..., T, S)  @  v (..., S, Dv)  -> out (..., T, Dv)

Aim for
-------
Five or six lines, no Python loops. Say the shape of every tensor out loud as you go.
"""

from __future__ import annotations

import math

import torch

# >>> HIDE
HINTS = [
    "Hint 1: q @ k.transpose(-2, -1) works for any number of leading dims and gives (..., T, S) scores. "
    "Scale them by 1 / math.sqrt(Dh) where Dh = q.shape[-1].",
    "Hint 2: build one bool 'allowed' tensor: start from `mask` (or None), AND it with "
    "torch.ones(T, S, dtype=torch.bool).tril() when is_causal. Then scores.masked_fill(~allowed, -inf).",
    "Hint 3: softmax(dim=-1) of an all -inf row is nan (0/0). Fix it after the softmax, e.g. "
    "weights.masked_fill(~allowed, 0.0), which also zeros the blocked entries of normal rows.",
]
# <<< HIDE


def attention(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    mask: torch.Tensor | None = None,
    is_causal: bool = False,
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    T, S, Dh = q.shape[-2], k.shape[-2], q.shape[-1]
    scores = q @ k.transpose(-2, -1) / math.sqrt(Dh)  # (..., T, S)

    allowed = mask
    if is_causal:
        causal = torch.ones(T, S, dtype=torch.bool, device=q.device).tril()  # key j <= query i
        allowed = causal if allowed is None else allowed & causal  # broadcasts

    if allowed is not None:
        scores = scores.masked_fill(~allowed, float("-inf"))
    weights = scores.softmax(dim=-1)  # an all -inf row gives nan here ...
    if allowed is not None:
        weights = weights.masked_fill(~allowed, 0.0)  # ... so zero blocked entries (and those rows)
    return weights @ v, weights  # (..., T, Dv), (..., T, S)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why divide by sqrt(Dh): if the entries of q and k are independent with mean 0 and variance
#   1, then q.k is a sum of Dh such products and has variance Dh. Dividing by sqrt(Dh) brings
#   the logits back to unit scale. Without it, large Dh pushes the softmax towards one-hot,
#   whose gradient is almost zero ("saturation"), and training stalls.
# * Cost: O(T * S * Dh) time for the scores plus O(T * S * Dv) for weights @ v, and O(T * S)
#   memory per head for the weights. For self-attention (S = T) that is quadratic in sequence
#   length. FlashAttention computes the same result without ever storing the (T, S) matrix,
#   by processing keys in tiles with an online (running-max) softmax.
# * Mask conventions (the classic trap):
#     F.scaled_dot_product_attention(attn_mask=bool)  True = MAY attend
#     nn.MultiheadAttention(attn_mask=bool)           True = BLOCKED
#     nn.MultiheadAttention(key_padding_mask=bool)    True = padding (BLOCKED)
#     float masks (both APIs)                         added to the scores (0 or -inf)
#   Converting between them is a `~`. Say which convention you use before writing code.
# * Fully masked rows: softmax over [-inf, ..., -inf] is 0/0 = nan, and a single nan poisons
#   the next layer and the loss. They occur with left padding, or a padding query row combined
#   with a key padding mask. Options: zero them after the softmax (here), use a large finite
#   negative number instead of -inf (e.g. torch.finfo(dtype).min; careful in fp16), or make
#   sure every query can see at least itself.
# * is_causal alignment: PyTorch aligns the triangle at the top-left, so for T != S query i
#   sees keys 0..i. During KV-cached decoding the queries are the LAST T positions and need the
#   bottom-right alignment (query i sees keys 0..S-T+i). Getting this wrong is a classic
#   decoding bug; see ar09.
# * Follow-ups: "Add dropout on the weights" (dropout(weights) before weights @ v, training
#   only). "Why softmax and not sigmoid?" (softmax makes a convex combination of values;
#   sigmoid attention exists but needs a bias/normalisation to train stably). "Memory for
#   T = 32k?" (32k^2 * 2 bytes = 2 GiB per head per sequence in fp16: hence FlashAttention).
# * Next: ar02 (multi-head), ar03 (building masks), ar08 (grouped-query), ar09 (KV cache).
# <<< HIDE
