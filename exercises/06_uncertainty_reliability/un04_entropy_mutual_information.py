"""un04 · Predictive Entropy and Mutual Information  (medium · 20 min)

Skills: reductions over the right axis, 0 log 0, Jensen's inequality (NumPy)     Similar: BALD (Houlsby et al. 2011)
Why it matters: "split total uncertainty into aleatoric and epistemic" is the standard question
for anyone claiming uncertainty expertise. Interviewers check the axes (samples vs classes), the
0 log 0 handling, the sign of the difference, and whether you know the caveats of the
decomposition.

Problem
-------
NumPy. `probs` has shape (S, N, C): S stochastic forward passes (MC dropout samples or ensemble
members), N inputs, C classes; every probs[s, n] is a probability vector. Use natural logs (nats)
and the convention 0 log 0 = 0.

  * entropy(p, axis=-1) -> array
        H(p) = -sum_c p_c log p_c along `axis`. Must be finite and warning-free when some p_c = 0
        (hint: clip inside the log with the given EPS).
  * uncertainty_decomposition(probs) -> (total, aleatoric, epistemic), three arrays of shape (N,)
        total     = H[ mean_s p_s ]            predictive entropy
        aleatoric = mean_s H[ p_s ]            expected entropy
        epistemic = total - aleatoric          mutual information I(y; theta | x), the BALD score
    By Jensen (H is concave) epistemic >= 0; round-off can make the difference -1e-16, so clip it
    at 0 before returning.

Examples
--------
    uniform over C classes: entropy = log C;  one-hot: entropy = 0
    members agree:             probs[:, n] identical        -> epistemic 0, aleatoric = total
    confident disagreement:    member s is one-hot on class s (S = C)
                               -> total = log C, aleatoric = 0, epistemic = log C
    all members uniform        -> aleatoric = log C, epistemic = 0

Shapes
------
    probs (S, N, C) -> mean over axis 0 (N, C) -> entropies over axis -1 -> (N,)

Aim for
-------
Three lines for the decomposition, no loops. Say which axis is which before writing them.
"""

from __future__ import annotations

import numpy as np

EPS = 1e-12  # given: clip probabilities to [EPS, 1] inside the log


def entropy(p: np.ndarray, axis: int = -1) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def uncertainty_decomposition(probs: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
