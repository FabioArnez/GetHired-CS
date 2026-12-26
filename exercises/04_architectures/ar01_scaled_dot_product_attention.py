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


def attention(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    mask: torch.Tensor | None = None,
    is_causal: bool = False,
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
