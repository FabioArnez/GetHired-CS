"""wm01 · Symmetric InfoNCE (CLIP Loss)  (medium · 20 min)

Skills: cosine-similarity logits, cross-entropy with arange labels   Similar: CLIP, SimCLR, VL-JEPA
Why it matters: the contrastive baseline every SSL / world-model interviewer expects you to
write in a few lines and then discuss: what the positive and negative terms do, why the
temperature matters, and why contrastive methods need large batches (the thing JEPA-style
regularisers such as VICReg and SIGReg try to avoid).

Problem
-------
Implement `info_nce(z_a, z_b, temperature=0.1) -> (loss, acc)`.

  * z_a, z_b: (B, D) float tensors. Row i of z_a and row i of z_b are a positive pair
    (two views / two modalities of the same item); every other row of the other tensor is
    a negative.
  * L2-normalise each row of both inputs (the loss must not depend on their norms).
  * logits = z_a_n @ z_b_n.T / temperature, shape (B, B); logits[i, j] = cos(a_i, b_j) / tau.
  * The correct "class" of row i is i, so labels = arange(B).
  * loss = mean of the two cross-entropies: rows (retrieve b from a) and columns
    (retrieve a from b), i.e. 0.5 * (CE(logits, labels) + CE(logits.T, labels)).
    Each cross-entropy is averaged over the batch. Return it as a 0-dim tensor with grad.
  * acc = fraction of rows i with argmax_j logits[i, j] == i (a -> b retrieval), a 0-dim
    float tensor without grad.
  * You may use F.normalize and F.cross_entropy.

Examples
--------
    z = torch.eye(4)                                   # 4 orthogonal, perfectly aligned pairs
    info_nce(z, z, temperature=1.0)  ->  (log(1 + 3 e^-1) = 0.7436, 1.0)
    info_nce(z, z, temperature=0.05) ->  (about 6e-9, 1.0)
    very large temperature           ->  loss close to log(B): every pair looks alike

Shapes
------
    z_a, z_b (B, D) -> logits (B, B) -> loss (), acc ()

Aim for
-------
No Python loops. Say out loud what the diagonal and the off-diagonal entries of the logit
matrix mean.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def info_nce(
    z_a: torch.Tensor, z_b: torch.Tensor, temperature: float = 0.1
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
