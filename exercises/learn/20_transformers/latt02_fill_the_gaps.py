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


def estimate(wanted: torch.Tensor, times: torch.Tensor, readings: torch.Tensor, width: float) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
