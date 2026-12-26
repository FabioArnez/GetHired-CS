"""lvec11 · Solve a Chain of Equations  (easy · 8 min)

Lesson: Solve, factor, project (learn/17_vectorising)
Kind: complete the missing lines.

Problem
-------
There are n equations for n unknowns. Equation i contains its own unknown and the one after it, and the last equation
contains only its own:

    own[0] * x[0] + after[0] * x[1]          = b[0]
                    own[1] * x[1] + after[1] * x[2] = b[1]
                    ...
                                own[n - 1] * x[n - 1] = b[n - 1]

Return x. Written as a matrix, almost all entries would be zeros, so the matrix is never built: `own` and `after`
hold everything there is to know.

Examples
--------
    solve_chain(own=[2, 1, 4], after=[1, 3], b=[8, 11, 12])   ->  [3.0, 2.0, 3.0]
    solve_chain(own=[5], after=[], b=[10])                    ->  [2.0]

Shapes
------
`own` and `b` have shape (n,), `after` has shape (n - 1,), the result has shape (n,). n is at least 1 and no number in
`own` is 0.

Aim for
-------
O(n) time and memory. A Python loop over the equations is fine: every step needs the result of the one before it.
"""

from __future__ import annotations

import numpy as np


def solve_chain(own: np.ndarray, after: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(own)
    x = np.zeros(n)
    # 1. start with the equation that has a single unknown
    # TODO: your code here
    raise NotImplementedError
    # 2. go through the other equations in an order in which only one unknown is left in each
    # TODO: your code here
    raise NotImplementedError
    return x
