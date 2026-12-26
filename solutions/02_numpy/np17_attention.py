"""np17 · Attention in NumPy  (medium · 25 min)

Skills: batched matmul over leading axes, masking with -inf, heads via reshape/transpose    Similar: ar02 (PyTorch)
Why it matters: attention is the core op of LLMs and of most world models (JEPA predictors,
video transformers). Writing it without a framework shows you know exactly what the shapes are,
where the scale goes, and what happens to masked and fully-masked rows.

Problem
-------
Implement, with NumPy only:

  * softmax(x, axis=-1) -> array shaped like x
        Numerically stable. Entries equal to -inf get probability 0; a slice that is entirely
        -inf gets all zeros (not nan).
  * causal_mask(T) -> (T, T) bool array, True where query t may attend to key s, i.e. s <= t.
  * scaled_dot_product_attention(q, k, v, mask=None) -> (out, weights)
        q (..., T, d), k (..., S, d), v (..., S, dv); any number of leading batch axes.
        weights = softmax(q @ k^T / sqrt(d)) over the S axis, shape (..., T, S);
        out = weights @ v, shape (..., T, dv).
        mask: optional bool array broadcastable to (..., T, S); True = may attend,
        False = blocked. A query whose keys are all blocked gets zero weights and a zero output.
  * multi_head_attention(x, Wq, Wk, Wv, Wo, n_heads, mask=None) -> (B, T, D)
        Self-attention on x (B, T, D). Projections have no bias: q = x @ Wq, etc., all (D, D).
        Split D into n_heads heads of size Dh = D // n_heads, run attention per head (scale
        1/sqrt(Dh)), merge the heads back to (B, T, D) and apply Wo. mask is broadcastable to
        (B, n_heads, T, T), e.g. causal_mask(T).

Examples
--------
    softmax(np.array([0.0, -np.inf]))            -> [1.0, 0.0]
    causal_mask(3)                               -> [[T, F, F], [T, T, F], [T, T, T]]
    q = k = np.zeros((2, 4)); v = np.array([[1.0, 2.0], [3.0, 4.0]])
    scaled_dot_product_attention(q, k, v)[0]     -> [[2.0, 3.0], [2.0, 3.0]]   (uniform weights)

Shapes
------
    x (B, T, D) -> x @ Wq (B, T, D) -> reshape (B, T, H, Dh) -> transpose (B, H, T, Dh)
    scores, weights (B, H, T, T) -> out (B, H, T, Dh) -> transpose/reshape (B, T, D) -> @ Wo

Aim for
-------
No Python loops over batch or heads: use `@` (it broadcasts over leading axes) and
np.swapaxes(k, -1, -2) for the transpose of the last two axes.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "softmax: subtract the max along the axis (keepdims=True). If the max is -inf (a fully masked row), "
    "replace it by 0 first; then exp gives all zeros and you divide by a safe denominator (1 where the sum is 0).",
    "Attention scores: q @ np.swapaxes(k, -1, -2) / np.sqrt(d) has shape (..., T, S). Apply the mask with "
    "np.where(mask, scores, -np.inf) BEFORE the softmax.",
    "Heads: q = (x @ Wq).reshape(B, T, H, Dh).transpose(0, 2, 1, 3) -> (B, H, T, Dh). After attention, "
    "out.transpose(0, 2, 1, 3).reshape(B, T, D) merges the heads; then multiply by Wo.",
]
# <<< HIDE


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # >>> SOLUTION
    m = np.max(x, axis=axis, keepdims=True)
    m = np.where(np.isfinite(m), m, 0.0)  # fully masked slice: avoid (-inf) - (-inf) = nan
    e = np.exp(x - m)  # every exponent <= 0 -> no overflow; exp(-inf) = 0
    s = np.sum(e, axis=axis, keepdims=True)
    return e / np.where(s > 0, s, 1.0)  # all-zero slice stays all zero
    # <<< SOLUTION


def causal_mask(T: int) -> np.ndarray:
    # >>> SOLUTION
    return np.tril(np.ones((T, T), dtype=bool))  # row t (query) sees columns s <= t
    # <<< SOLUTION


def scaled_dot_product_attention(
    q: np.ndarray, k: np.ndarray, v: np.ndarray, mask: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    d = q.shape[-1]
    scores = q @ np.swapaxes(k, -1, -2) / np.sqrt(d)  # (..., T, S)
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)  # broadcasting does the rest
    weights = softmax(scores, axis=-1)  # rows sum to 1 (or are all 0 if fully masked)
    return weights @ v, weights  # (..., T, dv), (..., T, S)
    # <<< SOLUTION


def multi_head_attention(
    x: np.ndarray,
    Wq: np.ndarray,
    Wk: np.ndarray,
    Wv: np.ndarray,
    Wo: np.ndarray,
    n_heads: int,
    mask: np.ndarray | None = None,
) -> np.ndarray:
    # >>> SOLUTION
    B, T, D = x.shape
    assert D % n_heads == 0, "D must be divisible by n_heads"
    H, Dh = n_heads, D // n_heads

    def split(t: np.ndarray) -> np.ndarray:  # (B, T, D) -> (B, H, T, Dh)
        return t.reshape(B, T, H, Dh).transpose(0, 2, 1, 3)

    q, k, v = split(x @ Wq), split(x @ Wk), split(x @ Wv)
    out, _ = scaled_dot_product_attention(q, k, v, mask)  # (B, H, T, Dh); scale uses Dh
    out = out.transpose(0, 2, 1, 3).reshape(B, T, D)  # merge heads
    return out @ Wo
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(B H T S Dh) time for the two matmuls, O(B H T S) memory for the weights. Quadratic
#   memory in sequence length is what FlashAttention removes (tiling + online softmax, never
#   materialising the T x S matrix).
# * Why 1/sqrt(d): if q and k entries are i.i.d. with unit variance, q.k has variance d. Without the
#   scale, logits grow like sqrt(d), the softmax saturates to one-hot, and its gradients vanish.
#   With heads, the scale uses the head size Dh, not D.
# * Masking convention: here True = may attend (same as the boolean attn_mask of
#   torch.nn.functional.scaled_dot_product_attention). nn.MultiheadAttention uses the OPPOSITE
#   (True = blocked). Mixing them up is a very common bug; say the convention out loud.
# * Fully masked rows: plain softmax gives nan (0/0) and the nan then spreads through the next
#   matmul to the whole batch in backward. Real code either guarantees one allowed key per row
#   (causal masks always allow the diagonal) or zeroes those rows, as here. A large negative
#   constant (-1e9) instead of -inf avoids nan but gives uniform weights over blocked keys.
# * Merging heads: after transpose the array is not contiguous; NumPy's reshape copies silently.
#   In PyTorch, .view fails there and you need .reshape or .contiguous().view.
# Follow-ups
#   - "Cross-attention?": q from x, k and v from a context (B, S, D); nothing else changes.
#   - "KV cache for decoding?": keep k, v of past tokens; each new token computes one row of scores
#     against the cache: O(T) per step instead of recomputing O(T^2).
#   - "Grouped-query / multi-query attention?": fewer k/v heads than q heads, each shared by a group
#     of q heads -- cuts the KV-cache memory.
#   - "Is attention permutation equivariant?": yes without positional information (and without a
#     causal mask): permuting the tokens permutes the outputs. Hence positional encodings (RoPE).
# Related: np02 (stable softmax), ar02 (PyTorch multi-head attention).
# <<< HIDE
