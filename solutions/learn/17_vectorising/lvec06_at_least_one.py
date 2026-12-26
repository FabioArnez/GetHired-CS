"""lvec06 · At Least One of Many Rare Events  (easy · 12 min)

Lesson: Numbers too large, too small, too close (learn/17_vectorising)
Kind: write it yourself.

Problem
-------
n independent events can happen, event i with probability `p[i]`. Return the probability that at least one of them
happens, as a Python float.

On paper: "at least one" is the opposite of "none", and the probability of none is the product of all (1 - p[i]).
Written like that in code, the answer is 0.0 for a thousand events of probability 1e-18 each, and the true answer is
1e-15. Your result must be accurate to at least 9 digits for tiny probabilities as well as for large ones.

Examples
--------
    at_least_one([0.5, 0.5])            ->  0.75
    at_least_one(np.full(1000, 1e-18))  ->  1e-15      (up to the last digit)
    at_least_one([0.2, 1.0])            ->  1.0        (one event is certain)
    at_least_one([])                    ->  0.0

Constraints
-----------
0 <= p[i] <= 1, both ends included. n can be 0 and can be 1 000 000.

Aim for
-------
No Python loop, O(n) time. Say aloud at which two places the direct formula loses its digits.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "What is 1 - 1e-18 in float64? The digits of a tiny p are gone before the product even starts.",
    "Work with the log of the probability of none: it is the sum of log(1 - p[i]). One function computes log(1 + x) "
    "without forming 1 + x. What is x here?",
    "Call that sum s. The answer is 1 - exp(s) with s close to 0: two nearly equal numbers again. `np.expm1(s)` is "
    "exp(s) - 1 without the loss.",
    "So: s = np.log1p(-p).sum(), and the answer is -np.expm1(s).",
]
# <<< HIDE


def at_least_one(p: np.ndarray) -> float:
    # >>> SOLUTION
    p = np.asarray(p, dtype=np.float64)
    with np.errstate(divide="ignore"):  # p = 1 gives log(0) = -inf, which is right here: "none" is impossible
        log_none = np.log1p(-p).sum()  # log of the probability that nothing happens
    return float(-np.expm1(log_none))  # 1 - exp(log_none), without subtracting two numbers close to 1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory.
# The direct formula 1 - np.prod(1 - p) loses digits twice. First in 1 - p, which rounds to 1 when p is below about
#   1e-16. Then in 1 - product, where the product is close to 1. Repairing only one of them does not help:
#   1 - np.exp(np.log1p(-p).sum()) is still 0.0 for the second example.
# log1p and expm1 are the pair to remember: log(1 + x) and exp(x) - 1 for x near 0.
# A certain event: log1p(-1) is -inf, the sum stays -inf, expm1(-inf) is -1, so the answer is exactly 1. An infinity
#   that means "impossible" goes through the whole calculation unharmed. No nan can appear, because nothing here
#   subtracts two infinities or multiplies one by 0.
# For tiny p the answer is close to p.sum(), which is a good way to check it in your head (and never larger than it).
# With no events the result is -0.0, which equals 0.0.
# <<< HIDE
