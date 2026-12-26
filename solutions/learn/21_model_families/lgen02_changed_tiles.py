"""lgen02 · Send Only the Tiles That Changed  (easy · 15 min)

Lesson: What a model is fed: tokens and patches (learn/21_model_families)
Kind: write it yourself.

Problem
-------
A camera watches a scene in which little happens. To save bandwidth, each new picture is cut into tiles, and only the
tiles that changed are sent.

`old` and `new` are two grey pictures of the same shape (height, width). `tile` is a pair `(tile_height, tile_width)`. The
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

# >>> HIDE
HINTS = [
    "Write a small helper that turns one picture into a table with one row per tile. Then the rest is about rows.",
    "Split each axis in two: which tile, and where in the tile. That makes (rows of tiles, tile_height, tiles per row, "
    "tile_width). Which two axes say which tile it is?",
    "Move those two to the front, then merge the first pair and the last pair. A reshape without the move gives strips of "
    "the picture that run through several tiles.",
    "With both tables: `((after - before).abs() > limit).any(dim=1)` is one True or False per tile. `torch.where(mask)[0]` "
    "or `mask.nonzero()[:, 0]` gives the numbers, and `after[mask]` the rows.",
]
# <<< HIDE


def changed_tiles(
    old: torch.Tensor, new: torch.Tensor, tile: tuple[int, int], limit: float
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    height, width = new.shape
    th, tw = tile
    down, across = height // th, width // tw  # how many tiles below each other and side by side

    def as_rows(picture: torch.Tensor) -> torch.Tensor:
        split = picture.reshape(down, th, across, tw)  # (tile row, pixel row, tile column, pixel column)
        moved = split.transpose(1, 2)  # (tile row, tile column, pixel row, pixel column)
        return moved.reshape(down * across, th * tw)  # (tiles, pixels per tile)

    before, after = as_rows(old), as_rows(new)
    changed = ((after - before).abs() > limit).any(dim=1)  # (tiles,)
    return torch.where(changed)[0], after[changed]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(height * width) time and memory. The merge after the move is a copy; the split and the move are views.
# The mistake to avoid: picture.reshape(down * across, th * tw) has the right shape and cuts strips out of the first rows of
#   the picture. With square tiles on a square picture nothing looks wrong, so test with four different lengths.
# The numbers can be found without the move: (new - old).abs() split into four axes, then .amax(dim=(1, 3)) > limit gives a
#   (down, across) table, and flattening it numbers the tiles in reading order. The move is needed for the content.
# If the pictures were uint8, as in most image files, `new - old` would wrap around: 3 - 5 becomes 254. Convert first.
# This is how an image model cuts its patches, plus the thought that not every patch is worth sending.
# <<< HIDE
