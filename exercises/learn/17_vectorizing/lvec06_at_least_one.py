"""lvec06 · At Least One of Many Rare Events  (easy · 12 min)

Lesson: Numbers too large, too small, too close (learn/17_vectorizing)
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
0 <= p[i] <= 1, both ends included. n can be 0 and can be 1,000,000.

Aim for
-------
No Python loop, O(n) time. Say aloud at which two places the direct formula loses its digits.
"""

from __future__ import annotations

import numpy as np


def at_least_one(p: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError
