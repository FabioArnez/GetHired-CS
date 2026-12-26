"""np10 · PCA via SVD and Whitening  (medium · 25 min)

Skills: centering, np.linalg.svd, explained variance, projections, whitening     Similar: sklearn PCA
Why it matters: PCA is the linear-algebra question every ML interview can ask, and the SVD
behind it is how you analyze representations: spectra, effective rank, dimensional collapse in
self-supervised learning (JEPA / VICReg-style regularizers act on exactly these eigenvalues).

Problem
-------
Implement the class PCA(n_components, whiten=False). X has shape (N, d) with N > d; write
k = n_components (1 <= k <= d). Keep these attribute names (the tests read them):

    fit(X) -> self, and sets
        mean_                      (d,)    column means of X
        components_                (k, d)  principal directions as ORTHONORMAL ROWS, sorted by
                                           decreasing variance (top right-singular vectors of
                                           the centered X)
        singular_values_           (k,)    the top-k singular values of the centered X
        explained_variance_        (k,)    variance along each component, s^2 / (N - 1)
                                           (the top eigenvalues of np.cov(X, rowvar=False))
        explained_variance_ratio_  (k,)    explained_variance_ / (total variance of X, summed
                                           over ALL d directions), so it sums to 1 only if k = d
    transform(X) -> Z (M, k)       Z = (X - mean_) @ components_.T; if whiten, also divide each
                                   column by sqrt(explained_variance_), so that Z has identity
                                   covariance on the training data.
    inverse_transform(Z) -> (M, d) map back (undo the whitening scale if whiten); exact when k = d.

and a function

    effective_rank(X) -> float     exp(entropy) of the normalized singular values of X, taken
                                   as given (NOT centered): p_i = s_i / sum_j s_j, entropy
                                   H = -sum_i p_i log p_i (terms with p_i = 0 count as 0).
                                   Equals r for r equal non-zero singular values, 1 for rank 1.

Singular vectors are only defined up to sign: any sign per component is accepted, as long as
transform and inverse_transform use the same components_. Use np.linalg.svd with
full_matrices=False; do not form the covariance matrix.

Examples
--------
    X = np.array([[2., 0.], [0., 1.], [-2., 0.], [0., -1.]])
    p = PCA(2).fit(X)
    p.mean_                       -> [0., 0.]
    p.components_                 -> [[+-1., 0.], [0., +-1.]]
    p.explained_variance_         -> [8/3, 2/3]
    p.explained_variance_ratio_   -> [0.8, 0.2]
    effective_rank(np.diag([3., 3., 0.]))   -> 2.0

Aim for
-------
One thin SVD, O(N d min(N, d)). No explicit loops; no np.cov in fit.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Center first: Xc = X - X.mean(axis=0). Then U, s, Vt = np.linalg.svd(Xc, full_matrices=False): "
    "the rows of Vt are the principal directions, already sorted by decreasing s.",
    "Covariance = Xc.T @ Xc / (N - 1) = V diag(s^2 / (N - 1)) V^T, so the variances are s**2 / (N - 1). "
    "The total variance is (s**2).sum() / (N - 1) over ALL singular values, not only the top k.",
    "transform: (X - mean_) @ components_.T, divided by np.sqrt(explained_variance_) if whiten. "
    "inverse: multiply back, then Z @ components_ + mean_ (orthonormal rows: the transpose inverts).",
]
# <<< HIDE


class PCA:
    def __init__(self, n_components: int, whiten: bool = False):
        self.n_components = n_components
        self.whiten = whiten

    def fit(self, X: np.ndarray) -> PCA:
        # >>> SOLUTION
        N = X.shape[0]
        k = self.n_components
        self.mean_ = X.mean(axis=0)
        Xc = X - self.mean_  # PCA is about variance around the mean: centering is essential
        # Thin SVD: Xc = U diag(s) Vt with U (N, r), s (r,) descending, Vt (r, d), r = min(N, d).
        _, s, Vt = np.linalg.svd(Xc, full_matrices=False)
        var = s**2 / (N - 1)  # eigenvalues of the sample covariance, without forming it
        self.components_ = Vt[:k]
        self.singular_values_ = s[:k]
        self.explained_variance_ = var[:k]
        self.explained_variance_ratio_ = var[:k] / var.sum()  # denominator: ALL directions
        return self
        # === STUB
        # # TODO: set self.mean_, self.components_, self.singular_values_,
        # #       self.explained_variance_ and self.explained_variance_ratio_, then return self
        # raise NotImplementedError
        # <<< SOLUTION

    def transform(self, X: np.ndarray) -> np.ndarray:
        # >>> SOLUTION
        Z = (X - self.mean_) @ self.components_.T  # coordinates in the principal basis (M, k)
        if self.whiten:
            Z = Z / np.sqrt(self.explained_variance_)  # unit variance per component
        return Z
        # <<< SOLUTION

    def inverse_transform(self, Z: np.ndarray) -> np.ndarray:
        # >>> SOLUTION
        if self.whiten:
            Z = Z * np.sqrt(self.explained_variance_)
        return Z @ self.components_ + self.mean_  # rows of components_ are orthonormal
        # <<< SOLUTION


def effective_rank(X: np.ndarray) -> float:
    # >>> SOLUTION
    s = np.linalg.svd(X, compute_uv=False)  # singular values only: cheaper than a full SVD
    p = s / s.sum()
    p = p[p > 0]  # 0 log 0 = 0
    return float(np.exp(-(p * np.log(p)).sum()))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why SVD and not eigh(cov): forming Xc^T Xc squares the condition number, so small variances
#   lose half their significant digits; the SVD of Xc works on the data directly. eigh(cov) is
#   fine (and cheaper) when N >> d and the spectrum is not extreme. For huge matrices use a
#   randomized SVD (Halko et al.) for the top k only.
# Complexity: thin SVD O(N d min(N, d)); transform O(M d k).
# Pitfalls:
#   * Forgetting to center: the first "component" then points toward the mean.
#   * Using U instead of V: U (N, r) holds the normalized scores (Xc V = U S), V the directions.
#   * Dividing the ratio by the top-k variance only: it then always sums to 1.
#   * Whitening with a near-zero variance explodes noise: real code uses sqrt(var + eps)
#     (ZCA / "PCA whitening" with a floor).
#   * Sign ambiguity: v and -v are equally valid. For reproducibility sklearn flips each
#     component so that the entry of largest |value| is positive; tests compare |<v, v_ref>|.
# PCA vs ZCA whitening: PCA whitening W = diag(1/sqrt(lambda)) V^T rotates into the eigenbasis;
#   ZCA W = V diag(1/sqrt(lambda)) V^T rotates back, keeping the output closest to the input
#   (used for image preprocessing and in whitening-based SSL such as W-MSE).
# Spectral view of representations (the research connection):
#   * The singular-value spectrum of a batch of embeddings (N, d) tells you how many
#     directions the model actually uses. Effective rank (Roy & Vetterli, 2007) =
#     exp(entropy of s / ||s||_1) is a smooth rank; RankMe (Garrido et al., 2023) uses it to
#     detect dimensional collapse in JEPA / SSL models without labels. VICReg's variance and
#     covariance terms (and SIGReg-style isotropy regularizers) push the covariance spectrum
#     toward flat, i.e. toward high effective rank.
#   * Quantization as a low-pass filter: project the representations of the quantized and the
#     full-precision model on the singular vectors of the full-precision ones and compare the
#     energy per component. One mechanism: quantization noise is roughly isotropic, so it
#     swamps the low-variance tail (small singular values) first while the top components
#     survive; the faithful part of the signal behaves like a truncated SVD. Ridge regression
#     (np07) applies the same kind of smooth spectral filter on purpose.
#   * Low-rank structure is also why LoRA and SVD-based weight compression work.
# Follow-ups:
#   * How many components? Smallest k with cumulative explained_variance_ratio_ >= 0.95, or a
#     scree-plot elbow.
#   * Reconstruction error of rank-k PCA = sum of the discarded eigenvalues * (N - 1)
#     (Eckart-Young: the truncated SVD is the best rank-k approximation in Frobenius norm).
#   * Kernel PCA: eigen-decompose the centered Gram matrix instead of the covariance.
#   * Mahalanobis distance = Euclidean distance after whitening (a classic OoD score on
#     features, Lee et al., 2018).
# Related: np07 (ridge as a spectral filter), np19 (Gaussians), np22 (normality tests).
# <<< HIDE
