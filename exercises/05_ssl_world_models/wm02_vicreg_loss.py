"""wm02 · VICReg Loss  (medium · 25 min)

Skills: per-dimension statistics, covariance matrices, off-diagonal masks     Similar: VICReg (Bardes et al., 2022)
Why it matters: VICReg is the standard non-contrastive anti-collapse regulariser and the
direct ancestor of the regularisers used in JEPA world models (VICReg-style terms in PLDM;
SIGReg in LeJEPA / LeWM replaces it). Expect to write it from memory and to say which collapse mode
each term prevents.

Problem
-------
Implement `vicreg_loss(z_a, z_b, sim_w=25.0, var_w=25.0, cov_w=1.0, gamma=1.0, eps=1e-4)`
returning a tuple `(total, inv, var, cov)` of 0-dim tensors, for two batches of embeddings
z_a, z_b of shape (N, D) (row i of each is a view of the same item):

  * Invariance: inv = mean squared error between z_a and z_b (F.mse_loss, mean over N*D).
  * Variance, per branch z: std_d = sqrt(Var_d(z) + eps) with the UNBIASED variance over the
    batch (divide by N - 1); v(z) = mean over d of max(0, gamma - std_d).
    var = (v(z_a) + v(z_b)) / 2.
  * Covariance, per branch z: centre z over the batch, C = z_c.T @ z_c / (N - 1), shape (D, D);
    c(z) = (sum of the squared OFF-diagonal entries of C) / D.
    cov = c(z_a) + c(z_b)   (a sum, as in the reference implementation).
  * total = sim_w * inv + var_w * var + cov_w * cov.
  Return the unweighted terms inv, var, cov alongside the total.

Examples
--------
    z_a = z_b = [[0.], [1.]]            # N = 2, D = 1: unbiased var 0.5, std sqrt(0.5001)
        inv = 0, var = 1 - 0.70718 = 0.29282, cov = 0 (no off-diagonal entries)
    z_a = z_b = [[1., 1.], [-1., -1.]]  # C = [[2, 2], [2, 2]] -> c = (2^2 + 2^2) / 2 = 4
        cov = 4 + 4 = 8
    all rows identical (complete collapse): std = sqrt(eps) = 0.01 -> var = 0.99 (its maximum)

Shapes
------
    z_a, z_b (N, D) -> std (D,), C (D, D) -> scalars

Aim for
-------
No loops. Build the off-diagonal part without a Python loop (mask with torch.eye, or
subtract the diagonal).
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def vicreg_loss(
    z_a: torch.Tensor,
    z_b: torch.Tensor,
    sim_w: float = 25.0,
    var_w: float = 25.0,
    cov_w: float = 1.0,
    gamma: float = 1.0,
    eps: float = 1e-4,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
