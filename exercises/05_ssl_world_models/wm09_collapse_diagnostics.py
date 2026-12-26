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


def per_dim_std(z: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def rankme(z: torch.Tensor, eps: float = 1e-7) -> float:
    # TODO: your code here
    raise NotImplementedError


def mean_pairwise_cosine(z: torch.Tensor) -> float:
    # TODO: your code here
    raise NotImplementedError
