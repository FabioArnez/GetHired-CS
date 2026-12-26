"""lvec12 · What the Known Directions Explain  (easy · 15 min)

Lesson: Solve, factor, project (learn/17_vectorising)
Kind: write it yourself.

Problem
-------
`v` is a vector with n numbers. Each row of `directions` is a direction in the same space. The directions are
perpendicular to each other (the dot product of two different rows is 0), but they may have any length above 0.

Split `v` into two vectors, `part` and `rest`:

  * part + rest = v;
  * `part` is a mixture of the directions;
  * `rest` is perpendicular to every direction.

Return the pair (part, rest). `v` must not be changed.

Examples
--------
    split(np.array([6.0, 3.0, 3.0]), np.array([[1.0, 2.0, 2.0], [2.0, -2.0, 1.0]]))
        ->  part = [4, 2, 5], rest = [2, 1, -2]        (2 times the first direction plus 1 time the second)
    split(np.array([3.0, 4.0]), np.array([[2.0, 0.0]]))
        ->  part = [3, 0], rest = [0, 4]

Shapes
------
`v` has shape (n,), `directions` has shape (k, n) with 0 <= k <= n; both results have shape (n,). With k = 0 nothing is
explained: `part` is all zeros.

Aim for
-------
O(k * n) time, no Python loop, no solver (np.linalg is not needed).
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "With a single direction d, the part is (d @ v) / (d @ d) times d.",
    "Perpendicular directions do not get in each other's way: work out every amount as if its direction were alone.",
    "`directions @ v` has shape (k,): one dot product per direction. The squared lengths, also (k,), are a sum of "
    "squares along axis 1.",
    "`amounts @ directions` is the mixture of the rows, with shape (n,). The rest is what is left of v.",
]
# <<< HIDE


def split(v: np.ndarray, directions: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    squared_lengths = (directions**2).sum(axis=1)  # (k,)
    amounts = (directions @ v) / squared_lengths  # (k,): how much of each direction
    part = amounts @ directions  # (k,) @ (k, n) -> (n,): the mixture
    return part, v - part
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(k * n) time, O(n + k) extra memory (plus the k * n squares).
# The twist: the lengths are not 1, so each amount is divided by the SQUARED length: one factor of the length makes the
#   dot product a distance along the direction, the other undoes the length of the direction itself.
# If the directions were not perpendicular, the parts would overlap and this would be wrong. Then the amounts have to be
#   found together, as a least-squares problem (np07), or the directions made perpendicular first.
# Removing a direction from vectors is a common step: subtracting the mean is the case of one direction of ones, and
#   "erase this concept from the hidden state" is the case of one learned direction.
# <<< HIDE
