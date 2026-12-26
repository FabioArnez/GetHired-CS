"""wm09 · Collapse Diagnostics: Per-Dimension Std and RankMe  (medium · 20 min)

Skills: batch statistics, singular values, entropy of a spectrum                Similar: RankMe (Garrido et al., 2023)
Why it matters: every SSL / world-model run needs label-free health checks, and "how would you
detect collapse?" is a standard follow-up once you have written a JEPA loss. Three numbers
cover the two failure modes: per-dimension std (complete collapse), RankMe (dimensional
collapse) and the mean pairwise cosine similarity (everything points the same way).

Problem
-------
For embeddings z of shape (N, D):

1. `per_dim_std(z) -> (D,)`: the standard deviation of each dimension over the batch
   (unbiased, i.e. z.std(dim=0)).
2. `rankme(z, eps=1e-7) -> float`: the effective rank of z (no centering):
       s = singular values of z;  p_k = s_k / sum(s) + eps;  RankMe = exp(-sum_k p_k log p_k)
   It is about D for isotropic Gaussian data, about k for rank-k data, about 1 when collapsed.
3. `mean_pairwise_cosine(z) -> float`: the mean cosine similarity over all ORDERED pairs
   (i, j) with i != j (the diagonal is excluded).

Examples
--------
    z = torch.randn(2000, 16)                 -> rankme ~ 16,  mean cosine ~ 0
    z = torch.ones(50, 8)                     -> per_dim_std = 0, rankme ~ 1, mean cosine = 1
    z = [[1, 0], [0, 1], [1, 1]]              -> mean cosine = (0 + 2 / sqrt(2)) / 3 = 0.4714
    rank-4 data in D = 16 (equal spectrum)    -> rankme ~ 4

Shapes
------
    z (N, D) -> std (D,);  singular values (min(N, D),);  cosine matrix (N, N)

Aim for
-------
torch.linalg.svdvals; no loops. Know which failure mode each metric detects.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "per_dim_std is one call. For RankMe you only need the singular values: torch.linalg.svdvals(z).",
    "p = s / s.sum() + eps is a probability-like vector over the spectrum; entropy = -(p * p.log()).sum(); "
    "return exp(entropy) as a float.",
    "Cosine: zn = F.normalize(z, dim=1); S = zn @ zn.T (N, N). The off-diagonal mean is "
    "(S.sum() - S.diagonal().sum()) / (N * (N - 1)).",
]
# <<< HIDE


def per_dim_std(z: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return z.std(dim=0)  # unbiased (N - 1)
    # <<< SOLUTION


def rankme(z: torch.Tensor, eps: float = 1e-7) -> float:
    # >>> SOLUTION
    s = torch.linalg.svdvals(z.double())  # float64: tiny singular values matter for the entropy
    p = s / s.sum() + eps  # eps keeps log finite for zero singular values
    entropy = -(p * p.log()).sum()
    return float(entropy.exp())
    # <<< SOLUTION


def mean_pairwise_cosine(z: torch.Tensor) -> float:
    # >>> SOLUTION
    N = z.shape[0]
    zn = F.normalize(z, dim=1)
    sim = zn @ zn.T  # (N, N), diagonal = 1
    return float((sim.sum() - sim.diagonal().sum()) / (N * (N - 1)))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Two collapse modes:
#     - complete collapse: every input maps to (almost) the same point. per_dim_std -> 0 in all
#       dimensions, mean cosine -> 1, RankMe -> 1.
#     - dimensional collapse: embeddings vary, but only in a low-dimensional subspace. per_dim_std
#       can look fine (a single direction spread across all coordinates gives non-zero std
#       everywhere!), but RankMe is small. This is why std alone is not enough.
# * RankMe = exp(Shannon entropy of the normalized singular values), the "effective rank" of Roy
#   & Vetterli. It is bounded by min(N, D), so use N >> D when measuring (N = 2 * D is too small:
#   even Gaussian data then shows an unequal spectrum). Garrido et al. report that it tracks
#   downstream performance without labels. No centering in the original definition; a large mean
#   shows up as one dominant singular value (which is itself a useful signal).
# * Cost: SVD is O(N D min(N, D)); for large N compute the (D, D) Gram matrix z.T @ z and take
#   the square roots of its eigenvalues (same singular values, O(N D^2) + O(D^3)).
# * In world models, compute these per time step (the embeddings of frame t across the batch),
#   and on predicted latents as well as encoded ones - a predictor can collapse on its own.
# * A healthy SIGReg-trained encoder should give per_dim_std ~ 1 and RankMe close to D; a healthy
#   L2-normalized contrastive encoder gives std ~ 1 / sqrt(D) per dimension (SimSiam's diagnostic).
# * Link to OoD detection (e.g. LaREx): the entropy of a latent distribution is a
#   per-sample uncertainty signal; RankMe is the same idea at the dataset level - an entropy of
#   the embedding spectrum as a health metric.
# * Pitfalls: std over the wrong axis (dim=1 gives per-sample spread); forgetting eps (log 0);
#   including the diagonal in the cosine mean (biases it toward 1 for small N); running SVD in
#   bf16 (unsupported / inaccurate).
# * Follow-ups: "Could you use RankMe as a regularizer?" (it is differentiable but expensive and
#   noisy; SIGReg / VICReg are cheaper); "How to detect collapse in a running job?" (log these
#   every few hundred steps on a fixed probe batch).
# <<< HIDE
