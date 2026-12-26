"""un11 · Selective Prediction: Risk–Coverage Curve and AURC  (medium · 20 min)

Skills: sorting, cumulative sums, tie groups with np.unique (NumPy)     Similar: Geifman et al. 2019 (AURC)
Why it matters: "let the model abstain when unsure" is the most deployable use of uncertainty,
and the risk-coverage curve is how safety teams evaluate it. The exercise trains the sorting +
cumsum pattern and a principled treatment of ties, which matter a lot for quantized or
verbalized (LLM) confidences.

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


def risk_coverage_curve(confidence: np.ndarray, loss: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def aurc(confidence: np.ndarray, loss: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError
