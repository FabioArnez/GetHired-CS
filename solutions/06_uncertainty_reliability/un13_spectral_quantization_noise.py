"""un13 · A Spectral View of Quantization Noise  (hard · 30 min)

Skills: PCA via SVD, projecting signal and noise on one basis (NumPy)     Similar: per-component SNR
Why it matters: aggregate SQNR hides WHERE quantization noise lands. Projected on the principal
directions of a representation, roughly isotropic rounding noise swamps the low-variance
directions first: SQNR decays with rank, so quantization acts as a low-pass filter on the
representation. Being able to compute this in a few lines, and to defend what it does and does
not explain, is the kind of research fluency a model-safety interview probes.

Problem
-------
NumPy. X (N, D) are float features of N inputs (N > D); X_q (N, D) the same features from the
quantized model (or X passed through a quantizer). E = X_q - X is the quantization noise.

  * spectral_sqnr(X, X_q) -> SpectralNoise(signal_var, noise_var, sqnr_db, cum_explained)
        1. Center X (subtract its column means) and take its principal directions v_1, ..., v_D
           with the SVD Xc = U S V^T, ordered by decreasing singular value.
        2. signal_var[k] = mean_n (Xc[n] . v_k)^2 = S_k^2 / N        (divide by N, not N - 1)
        3. noise_var[k]  = mean_n (E[n] . v_k)^2
           the second moment of the projected noise, NOT centered: a systematic rounding bias is part of
           the distortion (for round-to-nearest the mean is ~0 and this is the variance).
        4. sqnr_db[k] = 10 log10(signal_var[k] / noise_var[k])
        5. cum_explained[k] = sum_{j <= k} signal_var[j] / sum_j signal_var[j]
        All four arrays have shape (D,). The sign of each v_k is arbitrary and must not matter.
  * noise_bandwidth(sqnr_db, threshold_db=0.0) -> int
        The number of leading components before the first one whose SQNR falls below threshold_db
        (len(sqnr_db) if none does): how many directions survive quantization at that SNR.

Examples
--------
    X with covariance diag(4, 1) (after a rotation), noise isotropic with variance 0.01:
        signal_var ~ [4, 1], noise_var ~ [0.01, 0.01], sqnr_db ~ [26.0, 20.0], cum_explained ~ [0.8, 1.0]
    noise_bandwidth(np.array([30., 20., 5., -1., 3.]))       -> 3
    noise_bandwidth(np.array([30., 20., 5., -1., 3.]), 10.)  -> 2

Shapes
------
    X, X_q (N, D) -> Vt (D, D), projections (N, D) -> per-component statistics (D,)

Aim for
-------
One SVD and two matrix products; no loop over components. Explain the picture while coding.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np


class SpectralNoise(NamedTuple):
    signal_var: np.ndarray  # (D,) variance of the centered features along each principal direction
    noise_var: np.ndarray  # (D,) mean squared quantization noise along the same direction
    sqnr_db: np.ndarray  # (D,) 10 log10(signal_var / noise_var)
    cum_explained: np.ndarray  # (D,) cumulative fraction of the signal variance


# >>> HIDE
HINTS = [
    "Xc = X - X.mean(0); _, S, Vt = np.linalg.svd(Xc, full_matrices=False). The rows of Vt are the principal "
    "directions, already ordered by decreasing S.",
    "Projections of every sample on every direction: Xc @ Vt.T and E @ Vt.T, both (N, D). Their column-wise "
    "mean of squares gives signal_var and noise_var (for the signal it equals S**2 / N).",
    "sqnr_db = 10 * np.log10(signal_var / noise_var); cum_explained = np.cumsum(signal_var) / signal_var.sum().",
    "noise_bandwidth: below = sqnr_db < threshold_db; if below.any() the answer is np.argmax(below) (the first "
    "True), otherwise len(sqnr_db).",
]
# <<< HIDE


def spectral_sqnr(X: np.ndarray, X_q: np.ndarray) -> SpectralNoise:
    # >>> SOLUTION
    X = np.asarray(X, dtype=float)
    E = np.asarray(X_q, dtype=float) - X  # quantization noise, NOT centered
    Xc = X - X.mean(axis=0)
    _, S, Vt = np.linalg.svd(Xc, full_matrices=False)  # Xc = U diag(S) Vt, S descending
    n = X.shape[0]
    signal_var = S**2 / n  # = mean((Xc @ Vt.T) ** 2, axis=0), without forming the projection
    noise_var = np.mean((E @ Vt.T) ** 2, axis=0)  # squared projections: the sign of v_k cancels
    with np.errstate(divide="ignore"):
        sqnr = 10.0 * np.log10(signal_var / noise_var)  # inf where the noise is exactly 0
    cum = np.cumsum(signal_var) / signal_var.sum()
    return SpectralNoise(signal_var, noise_var, sqnr, cum)
    # <<< SOLUTION


def noise_bandwidth(sqnr_db: np.ndarray, threshold_db: float = 0.0) -> int:
    # >>> SOLUTION
    below = np.asarray(sqnr_db) < threshold_db
    return int(np.argmax(below)) if below.any() else int(below.size)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: SVD of the (N, D) centered matrix, O(N D^2); the noise projection O(N D^2). For N >> D,
#   eigh of the D x D covariance is cheaper in memory but squares the condition number (tiny trailing
#   eigenvalues lose precision, and those are exactly the components this analysis is about); with
#   N < D there are at most N - 1 non-zero components: restrict to them.
# * The 2-minute whiteboard version:
#     1. Draw the eigen-spectrum of the representation: lambda_k decays with k (a few dominant
#        directions, a long tail).
#     2. Uniform rounding noise is roughly white: each coordinate gets variance D^2 / 12, uncorrelated
#        across coordinates, so its projection on ANY unit direction has about the same variance
#        sigma_q^2. Draw it as a flat line.
#     3. SQNR_k = lambda_k / sigma_q^2 decays exactly like the spectrum: the top components are almost
#        untouched, the tail falls below 0 dB and is effectively erased. That is a low-pass filter in the
#        "frequency" ordering given by the principal components; noise_bandwidth is its cut-off.
#     4. Consequences: what the downstream head reads from the dominant directions survives; whatever
#        lived in the tail (fine detail, but also nuisance and noise-sensitive directions) is suppressed.
#        This is the offered mechanism for why moderate quantization can leave accuracy intact and even
#        improve robustness to input noise and calibration: it damps the low-variance directions that
#        high-frequency perturbations and over-confident logit contributions ride on.
# * Its limits (say them before the interviewer does):
#     - it is a statement about the representation's second-order statistics; robustness depends on the
#       head's sensitivity (Jacobian) to each direction: a low-variance direction can still carry a large
#       logit weight (then damping it hurts), so weight the SQNR by the head's sensitivity for a sharper
#       prediction;
#     - rounding noise is only approximately white and independent of the signal: at very low bit-widths,
#       with clipping, outlier channels, or per-channel scales, the noise becomes structured
#       (anisotropic, signal-dependent), and the flat-noise picture fails;
#     - it explains noise-robustness and calibration effects, not every robustness change: adversarial
#       robustness, OoD-detection shifts, or failures driven by a few outlier channels need other
#       explanations; and noise compounds across layers, which a single-layer analysis ignores.
# * Related: un12 (fake quantization, aggregate SQNR), un07 (feature-space OoD scores live in this
#   spectrum), un09 (latent rollout error norms depend on the latent geometry too).
# <<< HIDE
