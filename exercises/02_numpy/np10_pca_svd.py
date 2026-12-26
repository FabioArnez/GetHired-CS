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


class PCA:
    def __init__(self, n_components: int, whiten: bool = False):
        self.n_components = n_components
        self.whiten = whiten

    def fit(self, X: np.ndarray) -> PCA:
        # TODO: set self.mean_, self.components_, self.singular_values_,
        #       self.explained_variance_ and self.explained_variance_ratio_, then return self
        raise NotImplementedError

    def transform(self, X: np.ndarray) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError

    def inverse_transform(self, Z: np.ndarray) -> np.ndarray:
        # TODO: your code here
        raise NotImplementedError


def effective_rank(X: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError
