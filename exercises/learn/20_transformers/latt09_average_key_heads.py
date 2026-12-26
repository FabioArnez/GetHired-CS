"""latt09 · From Many Key Heads to a Few  (easy · 10 min)

Lesson: Generating quickly: caches and shared heads (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
An attention layer with `heads` heads makes its keys with one table of weights, `weight`, of shape
(heads * head_size, width). Head h owns the rows h * head_size to (h + 1) * head_size - 1: they turn a token of `width`
numbers into the key of that head, which has `head_size` numbers.

To make the KV cache smaller, neighbouring heads are going to share one key: the heads are divided into `groups` groups of
equal size, the first group being the first heads, and so on. The new table starts as the average of the old ones: for each
group, the weights of its heads are averaged, row by row (first row with first row, second row with second row).

`average_key_heads(weight, heads, groups)` returns the new table, of shape (groups * head_size, width). It does not change
`weight`.

Examples
--------
    4 heads of size 1, 2 groups, width 2:
    average_key_heads([[1, 0], [3, 2], [5, 5], [7, 1]], heads=4, groups=2)      ->  [[2, 1], [6, 3]]

    2 heads of size 2, 1 group, width 1: rows 0 and 1 belong to head 0, rows 2 and 3 to head 1
    average_key_heads([[1], [10], [3], [30]], heads=2, groups=1)                ->  [[2], [20]]

Constraints
-----------
`heads` is a multiple of `groups`, and the number of rows is a multiple of `heads`. Do not loop over heads or groups.

Aim for
-------
Name every axis of the reshaped table before you average.
"""

from __future__ import annotations

import torch


def average_key_heads(weight: torch.Tensor, heads: int, groups: int) -> torch.Tensor:
    rows, width = weight.shape
    head_size = rows // heads  # numbers in one key
    per_group = heads // groups  # heads that will share a key
    # 1. cut the rows, so that the group, the head within it and the row of the head each have an axis
    # TODO: your code here
    raise NotImplementedError
    # 2. average over the heads of each group, and put the groups under each other again
    # TODO: your code here
    raise NotImplementedError
