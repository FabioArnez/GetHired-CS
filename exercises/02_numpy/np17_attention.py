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


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def causal_mask(T: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def scaled_dot_product_attention(
    q: np.ndarray, k: np.ndarray, v: np.ndarray, mask: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def multi_head_attention(
    x: np.ndarray,
    Wq: np.ndarray,
    Wk: np.ndarray,
    Wv: np.ndarray,
    Wo: np.ndarray,
    n_heads: int,
    mask: np.ndarray | None = None,
) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
