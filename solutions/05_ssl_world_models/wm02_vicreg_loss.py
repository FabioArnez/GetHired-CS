"""wm02 · VICReg Loss  (medium · 25 min)

Skills: per-dimension statistics, covariance matrices, off-diagonal masks     Similar: VICReg (Bardes et al., 2022)
Why it matters: VICReg is the standard non-contrastive anti-collapse regularizer and the
direct ancestor of the regularizers used in JEPA world models (VICReg-style terms in PLDM;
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
  * Covariance, per branch z: center z over the batch, C = z_c.T @ z_c / (N - 1), shape (D, D);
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

# >>> HIDE
HINTS = [
    "Write two helpers: variance_term(z) and covariance_term(z), then combine. z.var(dim=0) is "
    "already unbiased (divides by N - 1).",
    "variance_term: std = torch.sqrt(z.var(dim=0) + eps); return F.relu(gamma - std).mean().",
    "covariance_term: zc = z - z.mean(0); C = zc.T @ zc / (N - 1); off = C - torch.diag(torch.diag(C)); "
    "return off.pow(2).sum() / D.",
]
# <<< HIDE


def vicreg_loss(
    z_a: torch.Tensor,
    z_b: torch.Tensor,
    sim_w: float = 25.0,
    var_w: float = 25.0,
    cov_w: float = 1.0,
    gamma: float = 1.0,
    eps: float = 1e-4,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    N, D = z_a.shape

    def variance_term(z: torch.Tensor) -> torch.Tensor:
        # Hinge on the STANDARD DEVIATION (not the variance): its gradient does not vanish
        # as z collapses, and eps keeps sqrt differentiable at 0.
        std = torch.sqrt(z.var(dim=0) + eps)  # (D,), unbiased variance over the batch
        return F.relu(gamma - std).mean()

    def covariance_term(z: torch.Tensor) -> torch.Tensor:
        zc = z - z.mean(dim=0)
        cov = zc.T @ zc / (N - 1)  # (D, D)
        off_diag = cov - torch.diag(torch.diagonal(cov))
        return off_diag.pow(2).sum() / D

    inv = F.mse_loss(z_a, z_b)
    var = 0.5 * (variance_term(z_a) + variance_term(z_b))
    cov = covariance_term(z_a) + covariance_term(z_b)
    total = sim_w * inv + var_w * var + cov_w * cov
    return total, inv, var, cov
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(N D^2) time and O(D^2) memory for the covariance matrices. With D = 8192 (the
#   paper's expander) the D x D matrix is the bottleneck, which is one practical argument for
#   sliced regularizers such as SIGReg (O(N D M) with M projections, no D x D matrix).
# * What each term prevents:
#     - invariance: none; it is the "prediction" term that collapse would trivially minimize.
#     - variance: COMPLETE collapse (every embedding the same point) - each dimension must keep
#       std >= gamma across the batch.
#     - covariance: DIMENSIONAL collapse (embeddings spread along only a few directions, so the
#       covariance has low rank) - it decorrelates the dimensions so information spreads out.
# * Pitfalls: hinge on the variance instead of the std (the gradient of max(0, 1 - var)
#   w.r.t. z goes to 0 as z collapses, while the std hinge keeps pushing); forgetting to center
#   before the covariance; including the diagonal; biased vs unbiased variance; dividing the
#   covariance sum by D^2 instead of D; forgetting that both branches are regularized.
# * Relation to SIGReg (wm03): VICReg constrains only the first two moments (a covariance
#   close to a diagonal matrix with std >= 1). SIGReg matches the WHOLE distribution of every
#   1-D projection to N(0, 1) via its characteristic function, so by Cramér-Wold it targets the
#   full isotropic Gaussian - including higher moments VICReg ignores - with no D x D matrix.
# * In JEPA world models the regularizer is usually applied per time step (each frame's
#   batch of embeddings should be spread out), as LeWM does with SIGReg (wm08).
# * Follow-ups: "Why not whiten directly (W-MSE, Barlow Twins)?" (Barlow Twins pushes the
#   cross-correlation matrix to the identity - a similar decorrelation idea); "Is the loss
#   scale-invariant?" (no: gamma fixes the scale, so embeddings are pushed to std >= 1);
#   "Under DDP?" (the statistics are over the batch - all_gather the embeddings, or
#   all_reduce sums and sums of outer products before computing std and C: the same
#   sufficient-statistics trick as SyncBatchNorm, ds06).
# <<< HIDE
