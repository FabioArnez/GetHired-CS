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

# >>> HIDE
HINTS = [
    "The function has no memory of earlier calls. So the whole order must be worked out again from the numbers it is given, "
    "and only then may the finished batches be skipped.",
    "A generator of your own: `gen = torch.Generator()`, then `gen.manual_seed(...)` with a number made from `seed` and "
    "`epoch`. It is independent of the global one.",
    "`torch.randperm(n_items, generator=gen).tolist()` is the whole epoch as ints.",
    "The first item that is still to come stands at position `done * batch_size`. Cut from there on, in steps of `batch_size`.",
]
# <<< HIDE


def rest_of_epoch(n_items: int, batch_size: int, seed: int, epoch: int, done: int) -> list[list[int]]:
    # >>> SOLUTION
    gen = torch.Generator()  # our own: neither reads nor moves the global generator
    gen.manual_seed(seed * 100_003 + epoch)  # one number per (seed, epoch), so nothing needs to be saved
    order = torch.randperm(n_items, generator=gen).tolist()  # the whole epoch, as in the uninterrupted run
    return [order[i : i + batch_size] for i in range(done * batch_size, n_items, batch_size)]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n_items) time and memory. The batches that are done cost no loading: only their positions are skipped. Going
#   through a data loader and throwing batches away would load all of them again.
# The idea is worth more than the code: if the order is a function of (seed, epoch), three small numbers describe the place in
#   the data completely. The other way is to save the state of the shuffling generator as it was at the START of the epoch,
#   together with the number of batches done. The state at the moment of stopping is not enough: the shuffle of the running
#   epoch was drawn before.
# Common mistakes: shuffling only what is left (a different order); seeding with `seed` alone (every epoch looks the same);
#   torch.manual_seed inside the function (it resets the global generator, so all dropout masks start again too).
# seed + epoch is the usual choice (PyTorch's DistributedSampler does it; you tell it the epoch with `set_epoch`). It makes
#   epoch 1 of seed 0 equal to epoch 0 of seed 1. That does no harm within a run, but two runs are then less independent than
#   they look, so the solution spreads the seeds apart.
# If the batch size changes when the run is resumed, count finished ITEMS and not batches.
# <<< HIDE
