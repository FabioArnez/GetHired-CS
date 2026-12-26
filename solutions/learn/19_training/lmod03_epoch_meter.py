"""lmod03 · Exact Means over Uneven Batches  (easy · 8 min)

Lesson: The training loop, line by line (learn/19_training)
Kind: complete the missing lines.

Problem
-------
`EpochMeter` keeps the records of one epoch. After every batch the training code calls

    meter.update({"loss": loss, "accuracy": accuracy}, count)

with a dict that maps the name of a metric to its **mean over this batch**, a tensor of shape (), and with `count`, the
number of examples in the batch. Batches may differ in size. A metric may be missing from some batches, because it is
expensive and computed only now and then.

`meter.means()` returns a dict from every name to the mean of that metric over all examples **for which it was reported**,
as Python floats.

The meter keeps a sum in `total[name]` and a number of examples in `count[name]`. It must not hold on to any tensor: a loss
that is kept keeps the record of how it was computed.

Examples
--------
    meter = EpochMeter()
    meter.update({"loss": torch.tensor(1.0)}, 4)
    meter.update({"loss": torch.tensor(4.0), "accuracy": torch.tensor(0.5)}, 2)
    meter.means()     ->  {"loss": 2.0, "accuracy": 0.5}          (1.0 * 4 + 4.0 * 2) / 6 = 2.0

Constraints
-----------
`count` is at least 1.

Aim for
-------
The exact mean over the examples, and memory that does not grow with the number of batches.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "`mean` is a tensor with one number. Which method gives that number to Python, without the record of how it was computed?",
    "A mean over `count` examples stands for the sum `mean.item() * count`.",
    "Two metrics may have been reported for different numbers of examples, so each name has a counter of its own.",
]
# <<< HIDE


class EpochMeter:
    def __init__(self):
        self.total: dict[str, float] = {}  # name -> sum of the metric over the examples
        self.count: dict[str, int] = {}  # name -> number of examples it was reported for

    def update(self, batch_means: dict[str, torch.Tensor], count: int) -> None:
        for name, mean in batch_means.items():
            if name not in self.total:
                self.total[name], self.count[name] = 0.0, 0
            # 1. add this batch to the sum and to the number of examples of this metric
            # >>> SOLUTION
            self.total[name] += mean.item() * count  # .item(): a number, not a tensor with its record
            self.count[name] += count
            # <<< SOLUTION

    def means(self) -> dict[str, float]:
        out = {}
        for name in self.total:
            # 2. the mean over the examples for which this metric was reported
            # >>> SOLUTION
            out[name] = self.total[name] / self.count[name]
            # <<< SOLUTION
        return out


# >>> HIDE
# Notes
# -----
# The twist: one counter per metric. With a single counter for the whole epoch, a metric that is missing from some batches
#   is divided by too many examples and comes out too small.
# The mean of batch means is exact only if all batches have the same size. The error is largest for a small last batch.
# mean.detach() * count instead of .item() also lets go of the record and does not make a GPU wait; then call .item() once
#   per epoch, in means().
# Which number is the right weight? The one the mean was divided by. For a loss per word that is the number of words in
#   the batch, not the number of sentences.
# <<< HIDE
