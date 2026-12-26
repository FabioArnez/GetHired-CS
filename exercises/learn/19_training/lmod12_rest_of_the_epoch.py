"""lmod12 · The Rest of the Epoch  (easy · 12 min)

Lesson: Training under limits (learn/19_training)
Kind: write it yourself.

Problem
-------
In every epoch a training run visits the items 0 to n_items - 1 once, in a shuffled order, in batches of `batch_size`. The
last batch of an epoch is smaller if the numbers do not divide evenly. The run may be stopped at any moment and started
again in a new process. All that is known then is three whole numbers: the seed of the run, the epoch it was in, and how
many batches of that epoch were done.

Write `rest_of_epoch(n_items, batch_size, seed, epoch, done)`. It returns the batches of that epoch that are still to come,
as a list of lists of ints: exactly the batches, in exactly the order, that a run without interruption would have seen. The
uninterrupted run asks the same function with done = 0.

  * The order depends on `n_items`, `seed` and `epoch` and on nothing else. Called again with the same numbers, today or
    tomorrow, the function gives the same answer.
  * Two epochs of one run have different orders, and so have two seeds. How you turn the numbers into a shuffle is up to you.
  * PyTorch's global random generator is not used and not touched: the model draws its dropout masks from it, and asking for
    the order of the data must not change them.

Examples
--------
    rest_of_epoch(5, 2, seed=0, epoch=0, done=0)    ->  for example [[4, 0], [2, 3], [1]]
    rest_of_epoch(5, 2, seed=0, epoch=0, done=1)    ->  then [[2, 3], [1]]
    rest_of_epoch(5, 2, seed=0, epoch=0, done=3)    ->  []
    rest_of_epoch(5, 2, seed=0, epoch=1, done=0)    ->  another order of the same five items

Constraints
-----------
0 <= n_items, 1 <= batch_size, 0 <= seed, 0 <= epoch, and `done` is between 0 and the number of batches of the epoch.

Aim for
-------
O(n_items), whatever `epoch` is. Return plain ints, not tensors.
"""

from __future__ import annotations

import torch


def rest_of_epoch(n_items: int, batch_size: int, seed: int, epoch: int, done: int) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
