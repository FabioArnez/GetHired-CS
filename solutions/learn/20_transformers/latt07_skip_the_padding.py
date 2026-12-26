"""latt07 · Positions That Skip the Padding  (easy · 10 min)

Lesson: Telling positions apart (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
A batch holds texts of different lengths, filled up with padding to the same number of places. The padding may stand in
front of a text, behind it, or both. A model wants to add a vector for its position to every token, and a text must get
the same position vectors however much padding stands around it: its first real token is at position 0, the next real
token at position 1, and so on.

`add_positions(x, real, table)` takes

  * `x`, shape (batch, time, dim): the vectors of the tokens;
  * `real`, shape (batch, time), bool: True for a token of the text, False for padding;
  * `table`, shape (longest, dim): row p is the vector for position p;

and returns a tensor of shape (batch, time, dim): every real token plus the vector for its position. Padding is returned
unchanged.

Examples
--------
    table = [[10], [20], [30]]                         # dim = 1

    x    = [[[1], [1], [1], [1]],                      real = [[F, F, T, T],
            [[1], [1], [1], [1]]]                              [T, T, T, F]]

    add_positions(x, real, table)  ->  [[[1], [1], [11], [21]],
                                        [[11], [21], [31], [1]]]

Constraints
-----------
The table has a row for every real token of the longest text. It may have fewer rows than there are places in the batch.
Do not loop over texts or places.

Aim for
-------
Say the shape of every step. Only the real tokens may need a row of the table.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "The position of a real token is the number of real tokens before it. Which running count gives you that?",
    "`real.cumsum(dim=1)` counts the real tokens up to and including each place. The first real token must get 0.",
    "Padding in front of a text then gets -1. Any valid row will do there, because it is not used: `.clamp(min=0)`.",
    "`table[place]` has shape (batch, time, dim). `real` has shape (batch, time): give it a last axis of length 1, and a "
    "product with it turns the vectors of the padding into zeros.",
]
# <<< HIDE


def add_positions(x: torch.Tensor, real: torch.Tensor, table: torch.Tensor) -> torch.Tensor:
    # 1. the position of every real token, counted within its own text; a valid row number for the padding
    # >>> SOLUTION
    place = (real.cumsum(dim=1) - 1).clamp(min=0)  # (batch, time)
    # <<< SOLUTION
    # 2. what is added: the row of the table for a real token, zeros for padding
    # >>> SOLUTION
    extra = table[place] * real.unsqueeze(-1)  # (batch, time, dim) * (batch, time, 1)
    # <<< SOLUTION
    return x + extra


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * time * dim).
# The twist: a position is a statement about the text and not about the place in the batch. With arange(time) a text with 3
#   places of padding in front would get the rows 3, 4, 5, ..., and the model would answer differently from the same text
#   without padding. This happens in practice when texts of different lengths are continued together: they are padded in
#   front, so that their last tokens stand in the same column.
# Padding behind the text keeps the last count, padding in front gets -1. Without the clamp, table[-1] would read the LAST
#   row; that does no harm here, because the padding is multiplied by 0, but it hides mistakes.
# For a method that uses distances only (a bias, a rotation), a shift of a whole text does not matter: all distances
#   within it are the same. Padding in the middle would still change them.
# The attention mask must hide the padding as well. Positions do not do that.
# <<< HIDE
