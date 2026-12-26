"""latt02 · Fill the Gaps in a Record  (easy · 15 min)

Lesson: Attention is a soft lookup (learn/20_transformers)
Kind: write it yourself.

Problem
-------
Several stations were measured together at n moments. `times` has shape (n,), and `readings` has shape (n, stations): row
j holds what all stations showed at times[j]. The moments are in no particular order and unevenly spaced.

Estimate the readings at m other moments, `wanted`, of shape (m,), with a soft lookup. A measurement counts more, the
closer it is in time. Its score for a wanted moment is

    score = -(wanted moment - time of the measurement) ** 2 / (2 * width ** 2)

and `width` says how far "close" reaches. For every wanted moment, the shares are the softmax of its scores over the
measurements, and the estimate is the mixture of the rows of `readings` with these shares.

Return a tensor of shape (m, stations).

Examples
--------
    times    = [0., 2., 50.]
    readings = [[10., 1.], [20., 3.], [90., 5.]]       2 stations

    estimate([1., 50.], times, readings, width=1.0)
        ->  [[15., 2.],        halfway between the first two; the third is far away
             [90., 5.]]        exactly at the third measurement
    estimate([-70.], times, readings, width=1.0)
        ->  [[10., 1.]]        far from everything: the nearest measurement wins

Constraints
-----------
n, m and stations are at least 1, and width > 0. A wanted moment may be very far from every measurement; the result
must still be a number. Do not loop over the moments.

Aim for
-------
O(m * n * stations) time. Say the shape of the table of scores before you write it, and which of its axes is which.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Query, key and value: a wanted moment, the time of a measurement, a row of `readings`. The score is a distance here "
    "and not a dot product, but the three steps stay the same.",
    "Every wanted moment meets every measurement: give each side an axis of its own, `wanted[:, None] - times[None, :]`, "
    "shape (m, n).",
    "One row of that table is one lookup, so the shares add up to 1 along dim 1.",
    "Use `.softmax(dim=1)` on the scores. With `exp` and a sum of your own, a far moment gives 0 / 0. Then "
    "(m, n) @ (n, stations) mixes the rows.",
]
# <<< HIDE


def estimate(wanted: torch.Tensor, times: torch.Tensor, readings: torch.Tensor, width: float) -> torch.Tensor:
    # >>> SOLUTION
    apart = wanted[:, None] - times[None, :]  # (m, n): row = wanted moment, column = measurement
    scores = -(apart**2) / (2 * width**2)  # (m, n), 0 at best
    shares = scores.softmax(dim=1)  # (m, n): every row adds up to 1
    return shares @ readings  # (m, n) @ (n, stations) -> (m, stations)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(m * n) for the table of scores, O(m * n * stations) for the mixture, O(m * n) memory.
# The twist: another score. Compare, share, mix does not care where the scores come from, as long as a better fit gives a
#   higher number. This one is known as a kernel smoother (Nadaraya-Watson) with a Gaussian kernel, decades older than
#   transformers. Attention with dot products is the variant whose notion of "close" is trained.
# `width` does the job of the scaling in the lesson: a small width makes the scores differ a lot and the lookup picks the
#   nearest measurement, a large one makes them equal and returns the mean of all measurements.
# Why softmax and not exp / sum: 70 moments away from everything, every exp(score) is stored as 0 and the shares would be
#   0 / 0 = nan. softmax subtracts the largest score first, so the nearest measurement keeps a term of exactly 1.
# The most common mistake is softmax(dim=0). The shapes are right, and each measurement distributes itself over the wanted
#   moments. A quick test: a station that always shows 7 must be estimated as 7.
# <<< HIDE
