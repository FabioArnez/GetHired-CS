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

# >>> HIDE
HINTS = [
    "Compare with a reference: build q, k, v yourself, call F.scaled_dot_product_attention and diff the "
    "outputs. Then test invariants one at a time: with n_heads=1 (no head split to get wrong), with T=1, "
    "with constant value vectors (output must equal them).",
    "Print weights.sum(-1): each query's attention weights must sum to 1. Which dimension did the softmax "
    "normalise? And what happens to the row sums if you zero some weights AFTER the softmax?",
    "Take a (1, 2, 4) tensor with distinct values and split it into 2 heads with _split_heads: head 0 must "
    "hold features 0-1 of BOTH positions. Does it? view() only reinterprets memory; it never moves data.",
    "The logits are divided by d_head. The variance argument (q.k has variance d_head for unit-variance "
    "entries) asks for sqrt(d_head).",
]
# <<< HIDE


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
        # >>> SOLUTION
        B, T, _ = t.shape
        # Features are laid out as [head 0 | head 1 | ...] inside each position, so split the LAST
        # axis into (n_heads, d_head) first, then move the head axis in front of the time axis.
        return t.view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        # === STUB
        # B, T, _ = t.shape
        # return t.view(B, self.n_heads, T, self.d_head)
        # <<< SOLUTION

    def forward(self, x: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        # >>> SOLUTION
        B, T, _ = x.shape
        q = self._split_heads(self.q_proj(x))
        k = self._split_heads(self.k_proj(x))
        v = self._split_heads(self.v_proj(x))
        # q.k is a sum of d_head products: variance ~ d_head, so divide by its square root.
        scores = q @ k.transpose(-2, -1) / self.d_head**0.5
        if mask is not None:
            # Mask BEFORE the softmax, so blocked keys get exactly zero weight and the allowed
            # weights still sum to one.
            scores = scores.masked_fill(~mask, float("-inf"))
        weights = scores.softmax(dim=-1)  # normalise over the keys (last axis)
        out = weights @ v
        out = out.transpose(1, 2).reshape(B, T, self.d_model)
        return self.out_proj(out)
        # === STUB
        # B, T, _ = x.shape
        # q = self._split_heads(self.q_proj(x))
        # k = self._split_heads(self.k_proj(x))
        # v = self._split_heads(self.v_proj(x))
        # scores = q @ k.transpose(-2, -1) / self.d_head
        # weights = scores.softmax(dim=-2)
        # if mask is not None:
        #     weights = weights.masked_fill(~mask, 0.0)
        # out = weights @ v
        # out = out.transpose(1, 2).reshape(B, T, self.d_model)
        # return self.out_proj(out)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The four bugs
# 1. Head split with view(B, H, T, Dh) and no transpose. view() reinterprets the flat memory of
#    (B, T, D): "head 0" then holds the first T*Dh numbers, i.e. several whole positions, so heads and
#    positions get mixed. Symptom: outputs depend on the wrong tokens (the causality check fails even
#    with a correct mask), and n_heads=1 hides the bug. Find it: split a small arange tensor and look.
#    Fix: view(B, T, H, Dh).transpose(1, 2), the exact inverse of the merge transpose(1, 2).reshape.
# 2. Scaling by d_head instead of sqrt(d_head). Logits become too small, the softmax too flat, and
#    attention too uniform: the model trains but worse. Only a numerical comparison with a reference
#    finds this one; no shape or invariant check does. Fix: / d_head ** 0.5.
# 3. softmax(dim=-2) normalises over the QUERIES: the weights of each column sum to one, not those of
#    each row. Symptom: weights.sum(-1) != 1, so a constant value vector is not returned unchanged,
#    and (with a causal mask) a query's weights depend on later queries. Fix: dim=-1 (the keys).
# 4. Mask applied after the softmax (weights zeroed afterwards). The blocked keys still contribute to
#    the normaliser, so the row sums fall below one and future tokens influence the past through the
#    denominator: exactly the causality symptom from the statement. Fix: masked_fill(~mask, -inf) on the
#    scores, before the softmax (or renormalise, which is the same thing done worse).
#
# Method worth saying out loud
# * Reference first: F.scaled_dot_product_attention (True = may attend) or nn.MultiheadAttention
#   (bool attn_mask with the OPPOSITE convention: True = blocked). Mask polarity is itself a classic bug.
# * Invariants: rows of the weights sum to one; constant values in -> the same values out; causal mask ->
#   perturbing token t leaves outputs < t unchanged; permuting the tokens (no mask) permutes the output.
# * Degenerate settings that switch one suspect off: n_heads=1 (split), T=1 (softmax/mask), d_head=1.
#
# Follow-ups
# * Why sqrt(d_head)? For i.i.d. unit-variance q and k, q.k has variance d_head; dividing by its square
#   root keeps the logits O(1) so the softmax does not saturate (vanishing gradients) at init.
# * A fully masked row: softmax over all -inf is nan. Guard it (let each token see itself, or use a
#   large finite negative number and zero the row afterwards).
# * Memory: the (B, H, T, T) weights are what FlashAttention avoids by tiling and recomputing.
# Related: ar02 (implement MHA from scratch), db03 (numerics of softmax and logsumexp).
# <<< HIDE
