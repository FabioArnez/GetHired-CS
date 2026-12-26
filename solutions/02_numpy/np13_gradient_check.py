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

# >>> HIDE
HINTS = [
    "Loop over every multi-index of x: `for idx in np.ndindex(x.shape):` works for any shape.",
    "For each idx: old = x[idx]; x[idx] = old + eps; fp = f(x); x[idx] = old - eps; fm = f(x); "
    "x[idx] = old. Then grad[idx] = (fp - fm) / (2 * eps).",
    "relative_error: elementwise |a - b| / np.maximum(np.abs(a) + np.abs(b), tiny), then take the max.",
]
# <<< HIDE


def numerical_gradient(f: Callable[[np.ndarray], float], x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    # >>> SOLUTION
    grad = np.zeros(x.shape, dtype=np.float64)
    for idx in np.ndindex(x.shape):
        old = x[idx]  # a scalar copy of the entry, not a view
        x[idx] = old + eps
        f_plus = float(f(x))
        x[idx] = old - eps
        f_minus = float(f(x))
        x[idx] = old  # restore exactly: f may read x through a closure later
        grad[idx] = (f_plus - f_minus) / (2.0 * eps)
    return grad
    # <<< SOLUTION


def relative_error(a: np.ndarray, b: np.ndarray, tiny: float = 1e-12) -> float:
    # >>> SOLUTION
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if a.size == 0:
        return 0.0
    # Denominator |a| + |b| makes the error scale-free; `tiny` avoids 0/0 where both are 0.
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(a) + np.abs(b), tiny)))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: 2 * x.size evaluations of f, so O(x.size * cost(f)). That is why you check a tiny model
#   (or a random subset of entries) and never a real one.
# * Why central differences: Taylor-expand f(x +- eps e_i). The even terms cancel in the difference,
#   so the truncation error is eps^2 * f''' / 6, versus eps * f'' / 2 for the forward difference
#   (f(x + eps) - f(x)) / eps. With eps = 1e-4 that is ~1e-8 against ~1e-4.
# * Choosing eps: total error ~ truncation (eps^2) + roundoff (machine_eps * |f| / eps). The sweet
#   spot in float64 is eps ~ 1e-5 to 1e-6. In float32 (machine eps ~ 1e-7) the roundoff term
#   is ~1e-2 at eps=1e-5: always gradient-check in float64.
# * Reading the relative error (float64): < 1e-7 correct; 1e-7 to 1e-4 look for kinks or a tiny
#   eps; > 1e-2 almost certainly a bug. The relative (not absolute) error matters because gradient
#   magnitudes vary by orders of magnitude between layers.
# * Pitfalls: (1) copying x and perturbing the copy while f reads the original through a closure
#   gives an all-zero gradient; (2) "x[idx] += eps; ...; x[idx] -= eps" does not always restore the
#   same float; (3) non-differentiable points (ReLU at 0, max ties, abs at 0): the two sides of the
#   kink give different slopes, so a mismatch there is not a bug -- use random inputs; (4) randomness
#   inside f (dropout, sampling) must be fixed with the same seed for both evaluations;
#   (5) integer arrays: x + eps is silently truncated -- use float64.
# Follow-ups
#   - "Check a 10M-parameter model?": check a random subset of entries, or a directional derivative:
#     for a random unit vector u, (f(x + eps u) - f(x - eps u)) / (2 eps) must equal <grad, u>.
#     Two f-calls total, and it catches most bugs.
#   - "What does torch do?": torch.autograd.gradcheck, which does exactly this in float64.
#   - "Complex-step derivative?": for analytic f, Im f(x + i h) / h has no subtractive cancellation,
#     so h can be 1e-20; not usable with non-analytic ops like abs or max.
# Related: np12 (MLP backprop), np14 (batch norm backward).
# <<< HIDE
