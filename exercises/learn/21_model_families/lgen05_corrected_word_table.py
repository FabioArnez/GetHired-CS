"""lgen05 · Correct a Table of Word Vectors  (easy · 10 min)

Lesson: Change a big model a little (learn/21_model_families)
Kind: complete the missing lines.

Problem
-------
A trained model holds one vector per word: `table`, shape (words, width). It is to learn a few new meanings, and the table
is too large to be trained again. `CorrectedTable(table, rank)` keeps it frozen and adds a correction of low rank. The vector
of word i becomes

    table[i]  +  sum over k of  own[i, k] * shared[k]

  * `table`: the given tensor, stored as a buffer (saved and moved with the module, never trained); this part is given;
  * `own`, shape (words, rank): a parameter, `rank` numbers for each word;
  * `shared`, shape (rank, width): a parameter, `rank` directions that all words share.

One of the two parameters starts at zero, the other at the random values of `torch.randn`. Choose so that both of these hold:

  * at the start every word has exactly its old vector, and training can still change the correction;
  * a word that never occurs in the training texts keeps exactly its old vector, however long the training goes on.

`forward(ids)` takes whole numbers of any shape, usually (batch, time), and returns the vectors of these words, shape
(batch, time, width).

Examples
--------
    layer = CorrectedTable(torch.randn(50, 8), rank=2)
    layer(torch.tensor([[4, 7, 4]]))              ->  shape (1, 3, 8), at the start equal to table[[4, 7, 4]]
    trained numbers: 50 * 2 + 2 * 8 = 116         in place of 50 * 8 = 400

    with table = [[1, 1, 1], [5, 5, 5]], own = [[0], [2]], shared = [[1, 0, 3]]:
    layer(torch.tensor([1, 0]))                   ->  [[7, 5, 11], [1, 1, 1]]

Aim for
-------
Look up first, then multiply: the cost must depend on the number of ids and not on the number of words in the table.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class CorrectedTable(nn.Module):
    def __init__(self, table: torch.Tensor, rank: int):
        super().__init__()
        words, width = table.shape
        self.register_buffer("table", table)  # frozen: a buffer is saved and moved, but never trained
        # 1. create the parameters `own` and `shared`: one of them zeros, the other torch.randn
        # TODO: your code here
        raise NotImplementedError

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        old = self.table[ids]  # (batch, time, width)
        # 2. add the correction of these words, without building the correction of all words
        # TODO: your code here
        raise NotImplementedError
