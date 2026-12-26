"""lmod05 · Batches with a Limit on Cells  (easy · 8 min)

Lesson: Batches of things of unequal length (learn/19_training)
Kind: complete the missing lines.

Problem
-------
A batch of sequences is padded to its longest sequence, so it takes (number of sequences) * (longest length) cells of
memory. A fixed number of sequences per batch is wasteful for short sequences and too much for long ones. Limit the
cells instead.

`lengths[i]` is the length of example i, and `order` lists the numbers of the examples in the order in which they are
to be visited. Go through `order` once and fill one batch at a time: the next example joins the current batch if the
batch, padded, then still has at most `max_cells` cells. Otherwise the current batch is finished, and the example
starts a new one. Return the batches as a list of lists of example numbers.

Examples
--------
    lengths = [3, 5, 2, 9, 1]

    batches_within(lengths, [0, 1, 2, 3, 4], 12)   ->  [[0, 1], [2], [3], [4]]
        (examples 0 and 1 take 2 * 5 = 10 cells; with example 2 it would be 3 * 5 = 15)
    batches_within(lengths, [4, 2, 0, 1, 3], 12)   ->  [[4, 2, 0], [1], [3]]
        (from short to long: the first batch takes 3 * 3 = 9 cells)

Constraints
-----------
0 <= lengths[i] <= max_cells, so every example fits into a batch of its own. `order` holds every example number once
and may be empty.

Aim for
-------
One pass over `order`, O(n) time.
"""

from __future__ import annotations


def batches_within(lengths: list[int], order: list[int], max_cells: int) -> list[list[int]]:
    batches: list[list[int]] = []
    batch: list[int] = []  # the batch that is being filled
    longest = 0  # the longest length in it
    for i in order:
        # 1. how many cells would the batch take, padded, if example i joined?
        # TODO: your code here
        raise NotImplementedError
        if cells > max_cells:
            # 2. finish the current batch and start an empty one
            # TODO: your code here
            raise NotImplementedError
        batch.append(i)
        longest = max(longest, lengths[i])
    if batch:
        batches.append(batch)  # the last one is finished by the end of `order`
    return batches
