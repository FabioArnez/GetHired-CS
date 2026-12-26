"""latt08 · A Number for Every Distance  (medium · 15 min)

Lesson: Telling positions apart (learn/20_transformers)
Kind: write it yourself.

Problem
-------
`scores` holds the attention scores of a text with itself, before the softmax: `scores[h, i, j]` is what head h gives to
the query at position i for the key at position j. Its shape is (heads, time, time).

Every head has one number for each distance. The distance is the position of the key minus the position of the query,

    d = j - i          (negative: the key stands before the query)

and `bias`, of shape (heads, 2 * reach + 1), holds the numbers for d = -reach, ..., -1, 0, 1, ..., reach, in this order.
A key that is farther away than `reach` gets the number for the end on its side: the first one for keys far before the
query, the last one for keys far behind it.

Return a new tensor of shape (heads, time, time): every score plus the number for its distance.

Examples
--------
    one head, reach = 1, bias = [[5, 0, 7]]            # before, same place, behind

    add_distance_bias(zeros of shape (1, 4, 4), bias)  ->  [[[0, 7, 7, 7],
                                                             [5, 0, 7, 7],
                                                             [5, 5, 0, 7],
                                                             [5, 5, 5, 0]]]

Constraints
-----------
`reach` is at least 0 and is not passed: it follows from the shape of `bias`. The text may be shorter or longer than
`reach`. Do not loop over heads or positions, and do not change the inputs. `bias` is trained, so gradients have to reach it.

Aim for
-------
One table of distances for all heads. Say its shape before you write it.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Work out on paper which column of `bias` belongs to d = -reach, to d = 0 and to d = reach. What do you add to d?",
    "A table of all distances, shape (time, time), comes from the positions 0, 1, ..., time - 1, once as a column (the "
    "queries) and once as a row (the keys).",
    "Distances beyond the reach take the number at the end: `clamp(-reach, reach)` before the shift.",
    "`bias[:, column]` with `column` of shape (time, time) keeps the axis of the heads and replaces the other one by two: "
    "(heads, time, time).",
]
# <<< HIDE


def add_distance_bias(scores: torch.Tensor, bias: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    reach = (bias.shape[1] - 1) // 2
    place = torch.arange(scores.shape[-1], device=scores.device)  # (time,)
    distance = place[None, :] - place[:, None]  # (time, time): key minus query, queries down the rows
    column = distance.clamp(-reach, reach) + reach  # (time, time): from 0 to 2 * reach
    return scores + bias[:, column]  # (heads, time, time)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(heads * time^2), the same as one pass over the scores. The table of columns does not depend on the scores:
#   it can be made once for the longest text and cut to size.
# The twist: the shift by `reach`, and the clamp BEFORE it. Without the clamp a far key before the query gets a negative
#   column, and indexing would quietly read the number from the other end of the table.
# The most likely mistake is query minus key. With a symmetric bias nobody would notice; the tests use different numbers for
#   "before" and "behind".
# A head can use this to look at the previous token only: a large number for d = -1 and small ones elsewhere.
# Every number is used by a whole diagonal, so its gradient is the sum over that diagonal.
# Follow-ups:
#   "How would you spend the numbers on longer distances?" One number per distance nearby, then one for each growing range of
#     distances (9 to 16, 17 to 32, ...): near places need to be told apart, far ones less so.
#   "Can it be done without training?" Subtract slope * abs(d), with a fixed slope per head. Then every distance has a value
#     of its own and nothing is learned.
#   "And with a rotation?" Then the distance enters through the dot product, and no table is added to the scores (ar06).
# <<< HIDE
