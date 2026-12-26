"""lgen02 · Send Only the Tiles That Changed  (easy · 15 min)

Lesson: What a model is fed: tokens and patches (learn/21_model_families)
Kind: write it yourself.

Problem
-------
A camera watches a scene in which little happens. To save bandwidth, each new picture is cut into tiles, and only the
tiles that changed are sent.

`old` and `new` are two gray pictures of the same shape (height, width). `tile` is a pair `(tile_height, tile_width)`. The
tiles do not overlap and cover the picture. They are numbered in reading order: along the upper row of tiles from left to
right, then along the next row.

A tile has changed if at least one of its pixels differs by **more than** `limit` between the two pictures.

Return two tensors:

  * `numbers`, shape (changed,), int64: the numbers of the changed tiles, ascending;
  * `content`, shape (changed, tile_height * tile_width): the pixels of these tiles in `new`, one tile per row. Within a
    tile the pixels stand in reading order as well.

Examples
--------
    old = [[1, 1, 1, 1, 1, 1],          new = [[1, 1, 1, 1, 1, 9],
           [1, 1, 1, 1, 1, 1],                 [1, 1, 1, 1, 1, 1],
           [1, 1, 1, 1, 1, 1],                 [1, 2, 1, 1, 1, 1],
           [1, 1, 1, 1, 1, 1]]                 [7, 1, 1, 1, 1, 1]]

    changed_tiles(old, new, (2, 3), limit=0)
        ->  numbers  [1, 2]
            content  [[1, 1, 9, 1, 1, 1], [1, 2, 1, 7, 1, 1]]
    changed_tiles(old, new, (2, 3), limit=6)
        ->  numbers  [1],  content  [[1, 1, 9, 1, 1, 1]]          7 - 1 is 6, and 6 is not more than 6

Constraints
-----------
`tile_height` divides the height and `tile_width` divides the width. Both pictures have the same dtype, float32 or int64.
Do not loop over tiles or pixels.

Aim for
-------
O(height * width) time. If nothing has changed, the shapes (0,) and (0, tile_height * tile_width) come out by themselves.
"""

from __future__ import annotations

import torch


def changed_tiles(
    old: torch.Tensor, new: torch.Tensor, tile: tuple[int, int], limit: float
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
