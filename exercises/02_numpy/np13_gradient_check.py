"""np13 · Gradient Checking with Finite Differences  (medium · 20 min)

Skills: central differences, in-place perturbation, relative error      Similar: CS231n grad check
Why it matters: whenever you hand-write a backward pass (custom op, fused kernel, a new loss for
a world model) the first question is "how do you know the gradient is right?". The answer is a
gradient check, and interviewers probe the details: central vs forward differences, choice of eps,
float64, and what relative error counts as a pass.

Problem
-------
Implement:

  * numerical_gradient(f, x, eps=1e-6) -> ndarray shaped like x
        f is a function of the array x returning a scalar. Estimate every partial derivative
        with central differences:

            grad[i] ~ (f(x + eps * e_i) - f(x - eps * e_i)) / (2 * eps)

        x can have any shape (use every entry). Perturb x IN PLACE and call f(x): f may ignore its
        argument and read x through a closure (typical when x is a weight inside a model).
        When you return, x must hold exactly its original values (save each entry and assign
        it back; do not "add eps, then subtract eps", which can change the last bits).
  * relative_error(a, b, tiny=1e-12) -> float
        max over entries of |a - b| / max(|a| + |b|, tiny). Returns 0.0 when a == b, including
        when both are 0.

Examples
--------
    x = np.array([1.0, -2.0, 3.0])
    numerical_gradient(lambda v: np.sum(v ** 2), x)         -> [2.0, -4.0, 6.0]   (to ~1e-9)
    relative_error(np.array([1.0, 0.0]), np.array([1.1, 0.0]))  -> 0.1 / 2.1 = 0.0476...
    relative_error(np.zeros(3), np.zeros(3))                -> 0.0

Aim for
-------
One pass over all entries (np.ndindex or a flat index), two f-calls per entry. Be ready to
explain why central differences (error O(eps^2)) beat forward differences (error O(eps)).
"""

from __future__ import annotations

from typing import Callable

import numpy as np


def numerical_gradient(f: Callable[[np.ndarray], float], x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def relative_error(a: np.ndarray, b: np.ndarray, tiny: float = 1e-12) -> float:
    # TODO: your code here
    raise NotImplementedError
