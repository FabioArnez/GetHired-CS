"""lvec11 · Solve a Chain of Equations  (easy · 8 min)

Lesson: Solve, factor, project (learn/17_vectorizing)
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

# >>> HIDE
HINTS = [
    "Which equation has a single unknown? That is where you can start.",
    "The last unknown is b[n - 1] / own[n - 1]. Which equation can be solved once you know it?",
    "Equation i: move after[i] * x[i + 1] to the other side, then divide by own[i].",
    "The loop runs from i = n - 2 down to 0: range(n - 2, -1, -1).",
]
# <<< HIDE


def solve_chain(own: np.ndarray, after: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(own)
    x = np.zeros(n)
    # 1. start with the equation that has a single unknown
    # >>> SOLUTION
    x[n - 1] = b[n - 1] / own[n - 1]
    # <<< SOLUTION
    # 2. go through the other equations in an order in which only one unknown is left in each
    # >>> SOLUTION
    for i in range(n - 2, -1, -1):
        x[i] = (b[i] - after[i] * x[i + 1]) / own[i]
    # <<< SOLUTION
    return x


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory. np.linalg.solve on the full matrix would need n * n numbers and about n ** 3 / 3 steps.
# The twist: the chain is an upper triangle, so it is solved from the last equation to the first. Starting at the top
#   leaves two unknowns in the first equation.
# In a full triangle, step i subtracts the contributions of ALL unknowns that are already known. Here there is only one,
#   which is why a single product is enough.
# With one more number per equation (the unknown before it) the matrix has three diagonals. One elimination pass turns
#   it into a chain like this one, still in O(n): that is how splines and simple heat equations are solved.
# <<< HIDE
