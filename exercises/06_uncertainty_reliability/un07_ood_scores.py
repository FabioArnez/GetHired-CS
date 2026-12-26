"""un07 · OoD Scores: MSP, Energy, Mahalanobis  (medium · 30 min)

Skills: stable logsumexp, tied Gaussians, Cholesky solves (NumPy)     Similar: MSP / energy / Mahalanobis baselines
Why it matters: the three post-hoc OoD baselines every detection paper compares against. An
interviewer for a safety or evaluation team expects you to write each in a few lines, get the
sign convention right, and explain what each one can and cannot see (logits vs features).

Problem
-------
NumPy. logits (N, C); features (N, D) from a penultimate layer; labels (N,) in {0, ..., K-1}.

  * msp(logits) -> (N,)
        Maximum softmax probability. Higher = more in-distribution. Stable for huge logits.
  * energy(logits, T=1.0) -> (N,)
        E(x) = -T * logsumexp(logits / T) over classes. LOWER energy = more in-distribution.
        Stable (use the max trick; no scipy).
  * fit_mahalanobis(features, labels, shrinkage=0.0) -> (means (K, D), cov (D, D))
        Class means mu_k, and ONE covariance shared by all classes: the pooled within-class
        covariance with the maximum-likelihood normalisation,
            S = (1/N) sum_i (x_i - mu_{y_i}) (x_i - mu_{y_i})^T,
        then shrunk towards a scaled identity: cov = (1 - shrinkage) * S + shrinkage * (tr(S) / D) * I.
  * mahalanobis_score(features, means, cov) -> (M,)
        min over classes k of the squared distance (x - mu_k)^T cov^{-1} (x - mu_k).
        Higher = more OoD. Do not form cov^{-1}: use a Cholesky factor and linear solves.

Sign convention: an "OoD score" is higher for more anomalous inputs. From these functions the
OoD scores are -msp, +energy and +mahalanobis; feed them to un03's metrics with OoD = positive
(or negate them with ID = positive; AUROC is the same).

Examples
--------
    msp(np.array([[1000., 1000.]]))            -> [0.5]
    energy(np.array([[0., 0.]]))               -> [-log 2]  = [-0.6931]
    energy(logits + 5) == energy(logits) - 5,  but  msp(logits + 5) == msp(logits)
    with means = [[0, 0]] and cov = diag(4, 1):
        mahalanobis_score([[2, 0], [0, 2]], ...)  -> [1.0, 4.0]   (the same Euclidean distance)

Aim for
-------
No loops over samples; at most a loop over classes (a vectorised pairwise-distance form avoids it).
"""

from __future__ import annotations

import numpy as np


def msp(logits: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def energy(logits: np.ndarray, T: float = 1.0) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def fit_mahalanobis(
    features: np.ndarray, labels: np.ndarray, shrinkage: float = 0.0
) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def mahalanobis_score(features: np.ndarray, means: np.ndarray, cov: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
