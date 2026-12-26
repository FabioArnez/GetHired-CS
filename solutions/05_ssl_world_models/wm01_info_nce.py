"""wm01 · Symmetric InfoNCE (CLIP Loss)  (medium · 20 min)

Skills: cosine-similarity logits, cross-entropy with arange labels   Similar: CLIP, SimCLR, VL-JEPA
Why it matters: the contrastive baseline every SSL / world-model interviewer expects you to
write in a few lines and then discuss: what the positive and negative terms do, why the
temperature matters, and why contrastive methods need large batches (the thing JEPA-style
regularizers such as VICReg and SIGReg try to avoid).

Problem
-------
Implement `info_nce(z_a, z_b, temperature=0.1) -> (loss, acc)`.

  * z_a, z_b: (B, D) float tensors. Row i of z_a and row i of z_b are a positive pair
    (two views / two modalities of the same item); every other row of the other tensor is
    a negative.
  * L2-normalize each row of both inputs (the loss must not depend on their norms).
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

# >>> HIDE
HINTS = [
    "InfoNCE is a B-way classification problem: for query a_i, which of the B keys b_j is its partner?",
    "Normalize with F.normalize(z, dim=-1). Then logits = za @ zb.T / temperature; labels = torch.arange(B).",
    "loss = 0.5 * (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels)); "
    "acc = (logits.argmax(dim=1) == labels).float().mean(), computed under torch.no_grad().",
]
# <<< HIDE


def info_nce(
    z_a: torch.Tensor, z_b: torch.Tensor, temperature: float = 0.1
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    B = z_a.shape[0]
    za = F.normalize(z_a, dim=-1)  # (B, D), unit rows: dot product = cosine similarity
    zb = F.normalize(z_b, dim=-1)
    logits = za @ zb.T / temperature  # (B, B); diagonal = positives, off-diagonal = negatives
    labels = torch.arange(B, device=z_a.device)
    # Row-wise CE: for each a_i, classify its partner among all b_j (a -> b).
    # Column-wise CE (= CE on the transpose): for each b_j, find its partner among all a_i.
    loss = 0.5 * (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels))
    with torch.no_grad():
        acc = (logits.argmax(dim=1) == labels).float().mean()
    return loss, acc
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(B^2 D) time for the similarity matrix and O(B^2) memory for the logits.
# * Reading the loss (Wang & Isola, 2020): for one direction,
#       L = -(1/B) sum_i s_ii / tau  +  (1/B) sum_i log sum_j exp(s_ij / tau).
#   The first term is ALIGNMENT (pull positives together); the second is UNIFORMITY (push all
#   pairs apart). The log-sum-exp is a kernel density estimate of the embedding density at
#   a_i (a von Mises-Fisher kernel on the sphere), so the uniformity term is (minus) a
#   resubstitution entropy estimate: minimizing it maximizes the entropy of the embeddings on
#   the hypersphere. This is how contrastive learning prevents collapse.
# * Mutual information view: I(a; b) >= log(B) - L_InfoNCE. The bound saturates at log B,
#   so more negatives = a tighter bound and a better estimator of the uniformity term; this is
#   why contrastive methods want batches of thousands. Across GPUs you all_gather the
#   embeddings from every rank so each rank sees all B_global negatives, and you need a
#   differentiable all_gather (or compute only the local rows of the logit matrix against the
#   gathered keys) -> ds04.
# * Temperature: small tau sharpens the softmax (focus on hard negatives, can be unstable);
#   large tau -> every pair looks similar and the loss tends to log B. CLIP learns
#   logit_scale = log(1 / tau), clamped so 1 / tau <= 100.
# * Common bugs: forgetting to normalize (the loss then rewards large norms); using
#   labels = ones or a one-hot matrix; only one direction when the task is symmetric;
#   computing acc with grad or on the wrong axis; dividing by tau before normalizing.
# * Where it shows up in this track: VL-JEPA uses a bidirectional InfoNCE to align predicted
#   embeddings with text embeddings; JEPA world models (LeWM, V-JEPA) avoid negatives and use a
#   regularizer (VICReg wm02, SIGReg wm03) or an EMA target (wm04, wm07) instead.
# * Follow-ups: "Why not just maximize cosine similarity of positives?" (complete collapse:
#   map everything to one point). "What does the loss look like at initialization?" (about
#   log B for random embeddings). "Hard-negative mining?" (lower tau, or reweight negatives).
# <<< HIDE
