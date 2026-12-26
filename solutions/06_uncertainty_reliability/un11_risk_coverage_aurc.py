"""un11 · Selective Prediction: Risk–Coverage Curve and AURC  (medium · 20 min)

Skills: sorting, cumulative sums, tie groups with np.unique (NumPy)     Similar: Geifman et al. 2019 (AURC)
Why it matters: "let the model abstain when unsure" is the most deployable use of uncertainty,
and the risk-coverage curve is how safety teams evaluate it. The exercise trains the sorting +
cumsum pattern and a principled treatment of ties, which matter a lot for quantised or
verbalised (LLM) confidences.

Problem
-------
NumPy. confidence (n,) float (higher = more trusted), loss (n,) float (for classification 1.0 if
the prediction is wrong, 0.0 if right; any non-negative loss works).

Selective prediction keeps the k most confident samples and abstains on the rest. For
k = 1, ..., n: coverage_k = k / n and selective risk_k = (sum of the losses of the kept samples) / k.

Ties: when several samples share a confidence, "the k most confident" is ambiguous. Use the
expected risk under a uniformly random order within every tie group: if k cuts through a group
of g tied samples whose losses sum to L_g, taking j of them contributes j * L_g / g.
(Without ties this is just sorting by confidence.) The result must not depend on the input order.

  * risk_coverage_curve(confidence, loss) -> (coverage (n,), risk (n,))
  * aurc(confidence, loss) -> float
        Area under the risk-coverage curve, defined as the mean of risk_k over k = 1..n.

Examples
--------
    confidence = [0.9, 0.8, 0.7, 0.6];  loss = [0, 0, 1, 0]
    risk_coverage_curve(...)  -> coverage [0.25, 0.5, 0.75, 1.0], risk [0, 0, 1/3, 1/4]
    aurc(...)                 -> 0.1458     ((0 + 0 + 1/3 + 1/4) / 4)

    confidence = [0.9, 0.5, 0.5];  loss = [0, 1, 0]      (a tie between a wrong and a right sample)
    risk      -> [0, 0.25, 1/3]    (k = 2 takes "half an error" in expectation: 0.5 / 2)
    aurc      -> 0.1944

Aim for
-------
O(n log n): one sort, then cumulative sums; np.unique(..., return_inverse=True, return_counts=True)
handles the tie groups without loops.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Without ties: order = np.argsort(-confidence); risk = np.cumsum(loss[order]) / np.arange(1, n + 1).",
    "With ties, the expected cumulative loss after k kept samples is (loss of all groups fully above the cut) "
    "+ (number taken from the current group) * (mean loss of that group).",
    "np.unique(-confidence_sorted, return_inverse=True, return_counts=True) labels every sorted position with "
    "its group g; np.bincount(inv, weights=sorted_loss) gives each group's total loss; the group's start "
    "position is the cumsum of the counts before it.",
    "expected_cum_loss[k-1] = loss_before[g] + (k - start[g]) * group_loss[g] / count[g] with g = inv[k-1]; "
    "risk = expected_cum_loss / k.",
]
# <<< HIDE


def risk_coverage_curve(confidence: np.ndarray, loss: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    conf = np.asarray(confidence, dtype=float)
    loss = np.asarray(loss, dtype=float)
    n = conf.size
    order = np.argsort(-conf, kind="stable")
    c, l_sorted = conf[order], loss[order]
    # Tie groups, in decreasing confidence (-c is increasing, so np.unique keeps the order).
    _, inv, counts = np.unique(-c, return_inverse=True, return_counts=True)
    group_loss = np.bincount(inv, weights=l_sorted)
    start = np.r_[0, np.cumsum(counts)[:-1]]  # number of samples ranked above each group
    loss_before = np.r_[0.0, np.cumsum(group_loss)[:-1]]  # loss of the groups above each group
    k = np.arange(1, n + 1)
    # Expected loss of the first k under random tie-breaking: full groups above + a fraction of this one.
    expected = loss_before[inv] + (k - start[inv]) * group_loss[inv] / counts[inv]
    return k / n, expected / k
    # <<< SOLUTION


def aurc(confidence: np.ndarray, loss: np.ndarray) -> float:
    # >>> SOLUTION
    _, risk = risk_coverage_curve(confidence, loss)
    return float(risk.mean())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(n log n) for the sort; everything else O(n).
# * Reading the curve: risk at coverage 1 is the plain error rate; a good confidence makes the curve
#   rise from ~0 at low coverage. Report an operating point too: "risk at 80% coverage" or "coverage at
#   2% risk" is what a deployment decision needs.
# * Ties: a stable sort silently breaks ties by input order, so the curve (and AURC) changes if you
#   shuffle the data: a real bug with quantised confidences, few-bit models, or LLMs that say "90%".
#   Expected risk under random tie-breaking (equivalently: linear interpolation of the cumulative loss
#   inside each group) is order-free. Pessimistic/optimistic tie-breaking bound it.
# * AURC is the mean over k of risk_k (the discrete version; a trapezoid over coverage differs only
#   at the edges). Oracle: rank all correct samples first; with error rate r and n samples,
#   AURC* = (1/n) sum_{k > (1 - r) n} (k - (1 - r) n) / k  ~  r + (1 - r) log(1 - r) for large n.
#   E-AURC = AURC - AURC* removes the part explained by the error rate alone (Geifman et al. 2019).
# * The known pitfall (Jaeger et al. 2023; Traub et al. 2024): AURC mixes two things, the base accuracy
#   and the ranking quality. A more accurate model can win on AURC with a worse confidence ranking.
#   To compare confidence scores for the SAME classifier, AURC is fine; across classifiers, also report
#   the failure-detection AUROC (positives = errors, score = -confidence, un03) and accuracy, or the
#   AUGRC proposed by Traub et al.
# * Follow-ups:
#     - "Guarantee the risk at deployment?" Pick the threshold on a calibration set with a bound:
#       SGR (Geifman & El-Yaniv 2017) or conformal risk control / Learn-then-Test (un08 notes).
#     - "Which confidence?" MSP, MC-dropout or ensemble agreement (un04-un06), a learned selector
#       (SelectiveNet), or for LLMs P(True) / semantic entropy. Temperature scaling (un02) can change
#       the MSP ranking slightly, hence AURC.
#     - "Relation to calibration?" None directly: AURC only uses the ranking (invariant to any monotone
#       transform of confidence), ECE only the values.
# * Related: un01 (calibration), un03 (AUROC for failure detection), un08 (conformal abstention).
# <<< HIDE
