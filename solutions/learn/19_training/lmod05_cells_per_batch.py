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

# >>> HIDE
HINTS = [
    "Padding makes every row of a batch as long as the longest one. If a long example joins, what happens to the rows "
    "that are already there?",
    "After joining there are `len(batch) + 1` rows, each as long as the larger of `longest` and `lengths[i]`.",
    "When the example does not fit: append `batch` to `batches`, then start again with an empty list and `longest = 0`.",
]
# <<< HIDE


def batches_within(lengths: list[int], order: list[int], max_cells: int) -> list[list[int]]:
    batches: list[list[int]] = []
    batch: list[int] = []  # the batch that is being filled
    longest = 0  # the longest length in it
    for i in order:
        # 1. how many cells would the batch take, padded, if example i joined?
        # >>> SOLUTION
        cells = (len(batch) + 1) * max(longest, lengths[i])
        # <<< SOLUTION
        if cells > max_cells:
            # 2. finish the current batch and start an empty one
            # >>> SOLUTION
            batches.append(batch)
            batch, longest = [], 0
            # <<< SOLUTION
        batch.append(i)
        longest = max(longest, lengths[i])
    if batch:
        batches.append(batch)  # the last one is finished by the end of `order`
    return batches


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) memory for the result.
# The twist: a long newcomer makes every row that is already in the batch longer, so its cost is not its own length but
#   the new longest length times the new number of rows. Adding up the lengths (3 + 5 + 2 = 10) counts real tokens only.
# batch = [] makes a new list. batch.clear() would empty the list that was appended to `batches` a moment ago.
# The list can be handed to a DataLoader as it is: DataLoader(data, batch_sampler=batches, collate_fn=...) fetches the
#   examples of each inner list and gives them to collate_fn. This is how "tokens per batch" is set in place of
#   "sentences per batch". Batches then differ in their number of examples, so a mean over batches needs weights.
# `order` decides the waste: sorted by length there is little padding, in a random order more. Shuffle, sort within
#   blocks of a few hundred examples, cut, and shuffle the finished batches: little padding and still random.
# <<< HIDE
