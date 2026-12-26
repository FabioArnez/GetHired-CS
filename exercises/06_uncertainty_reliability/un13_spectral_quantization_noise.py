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


def spectral_sqnr(X: np.ndarray, X_q: np.ndarray) -> SpectralNoise:
    # TODO: your code here
    raise NotImplementedError


def noise_bandwidth(sqnr_db: np.ndarray, threshold_db: float = 0.0) -> int:
    # TODO: your code here
    raise NotImplementedError
