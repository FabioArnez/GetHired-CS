"""db02 · Broken Attention (4 bugs)  (medium · 25 min)

Skills: attention internals, head bookkeeping, masking, reference tests      Similar: F.scaled_dot_product_attention
Why it matters: attention is the op most often re-implemented by hand, in interviews and in research
code, and its bugs are silent: every shape is right and the model still trains, just worse. The skill
is to test it against a trusted reference and against invariants (causality, rows that sum to one).

The situation
-------------
`MultiHeadSelfAttention(d_model, n_heads)` should compute standard multi-head self-attention:

    Q, K, V = q_proj(x), k_proj(x), v_proj(x)                 each (B, T, d_model)
    head h uses features h*d_head:(h+1)*d_head of Q, K and V  (the nn.MultiheadAttention convention)
    head_h  = softmax(Q_h K_h^T / sqrt(d_head), over the keys) V_h
    output  = out_proj(concatenation of the heads)            (B, T, d_model)

`mask` is an optional bool tensor broadcastable to (B, n_heads, T, T); True means "query i may attend
to key j" (the F.scaled_dot_product_attention convention). Every query may attend to at least one key.

A colleague's small language model trains with this module, but reaches a clearly worse loss than the
same model built on nn.MultiheadAttention. A sanity check shows that, with a causal mask, changing the
LAST token changes the outputs at EARLIER positions. There are exactly 4 bugs, all in `_split_heads`
and `forward`. Fix them without changing the signatures or the attribute names.

What the tests check
--------------------
  * Agreement with a reference built on F.scaled_dot_product_attention (no mask, causal mask,
    key-padding mask) and with nn.MultiheadAttention loaded with the same weights.
  * Causality: with a causal mask, perturbing the last token leaves earlier outputs unchanged.
  * Convexity: if every position has the same value vector, attention returns exactly that vector.

Shapes
------
    x (B, T, d_model) -> q, k, v (B, n_heads, T, d_head) -> scores (B, n_heads, T, T) -> out (B, T, d_model)

Aim for
-------
Before reading the code closely, write the invariants the output must satisfy, then test each one.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class MultiHeadSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int):
        super().__init__()
        if d_model % n_heads != 0:
            raise ValueError(f"d_model={d_model} is not divisible by n_heads={n_heads}")
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.q_proj = nn.Linear(d_model, d_model)
        self.k_proj = nn.Linear(d_model, d_model)
        self.v_proj = nn.Linear(d_model, d_model)
        self.out_proj = nn.Linear(d_model, d_model)

    def _split_heads(self, t: torch.Tensor) -> torch.Tensor:
        """(B, T, d_model) -> (B, n_heads, T, d_head)."""
        B, T, _ = t.shape
        return t.view(B, self.n_heads, T, self.d_head)

    def forward(self, x: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        B, T, _ = x.shape
        q = self._split_heads(self.q_proj(x))
        k = self._split_heads(self.k_proj(x))
        v = self._split_heads(self.v_proj(x))
        scores = q @ k.transpose(-2, -1) / self.d_head
        weights = scores.softmax(dim=-2)
        if mask is not None:
            weights = weights.masked_fill(~mask, 0.0)
        out = weights @ v
        out = out.transpose(1, 2).reshape(B, T, self.d_model)
        return self.out_proj(out)
