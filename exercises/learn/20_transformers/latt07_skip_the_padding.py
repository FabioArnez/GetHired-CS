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


def add_positions(x: torch.Tensor, real: torch.Tensor, table: torch.Tensor) -> torch.Tensor:
    # 1. the position of every real token, counted within its own text; a valid row number for the padding
    # TODO: your code here
    raise NotImplementedError
    # 2. what is added: the row of the table for a real token, zeros for padding
    # TODO: your code here
    raise NotImplementedError
    return x + extra
