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

# >>> HIDE
HINTS = [
    "Entropy: p * log(p) is 0 * (-inf) = nan when p = 0. Take the log of np.clip(p, EPS, 1.0): p = 0 then "
    "contributes 0 * log(EPS) = 0 exactly.",
    "total: average the probabilities over the sample axis FIRST, then take the entropy. aleatoric: take the "
    "entropy of every sample FIRST, then average. The order of mean and H is the whole story.",
    "epistemic = np.maximum(total - aleatoric, 0.0).",
]
# <<< HIDE


def entropy(p: np.ndarray, axis: int = -1) -> np.ndarray:
    # >>> SOLUTION
    p = np.asarray(p, dtype=float)
    # clip only inside the log: p = 0 multiplies a finite number, so 0 log 0 = 0 with no warning
    return -np.sum(p * np.log(np.clip(p, EPS, 1.0)), axis=axis)
    # <<< SOLUTION


def uncertainty_decomposition(probs: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    probs = np.asarray(probs, dtype=float)
    total = entropy(probs.mean(axis=0))  # H[E_s p_s]      (N,)
    aleatoric = entropy(probs).mean(axis=0)  # E_s H[p_s]  (N,)
    epistemic = np.maximum(total - aleatoric, 0.0)  # >= 0 by Jensen; clip round-off
    return total, aleatoric, epistemic
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(S N C) time, O(N C) extra memory.
# * Interpretation (say it with the formula): I(y; theta | x) = H[E p] - E H[p]. High when members are
#   individually confident but disagree (the model "does not know"), zero when they agree, whatever
#   the agreed distribution. Aleatoric = what every member thinks is irreducible noise.
#   Bounds: 0 <= epistemic <= total <= log C, and epistemic <= log S (only S members to disagree).
# * Pitfalls: averaging entropies and calling it total; averaging logits instead of probabilities
#   (that is a different predictive distribution); log2 vs ln (be explicit about bits vs nats);
#   computing log(p) of the mean where the mean has exact zeros (clip!); forgetting the clip at 0.
# * Caveats an expert should raise:
#     - With S = 5 ensemble members or 10-30 MC-dropout samples, MI is a biased plug-in estimate
#       (biased downwards: E_s H[p_s] is unbiased, but H is concave, so the entropy of a sample mean
#       underestimates the entropy of the true posterior mean on average).
#     - The additive split is contested: Wimmer et al. (2023) show the entropy/MI decomposition can
#       violate desirable properties; alternatives include variance-based measures, expected pairwise
#       KL, and credal-set approaches. MC dropout's posterior is crude, so its "epistemic" is too.
#     - "Aleatoric" is relative to the input representation: noise at one resolution is structure at
#       another (cf. state aliasing in RL, partial observability in world models).
# * Follow-ups:
#     - "Active learning?" BALD picks the inputs with the largest MI (Gal et al. 2017 with MC dropout);
#       BatchBALD fixes redundancy in batches.
#     - "OoD detection with MI?" Works for far-OoD with good ensembles; MSP/energy (un07) often
#       compete. Report AUROC (un03).
#     - "LLMs?" Token entropy mixes lexical and semantic uncertainty; semantic entropy (Kuhn et al.
#       2023, Farquhar et al. 2024) clusters sampled answers by meaning before taking the entropy,
#       a strong hallucination-detection baseline.
#     - "Regression?" The analogue is the law of total variance: total = E[var] + var[E] (un06).
# * Related: un05 (MC dropout samples), un06 (ensembles, regression), un03 (evaluate as a detector).
# <<< HIDE
