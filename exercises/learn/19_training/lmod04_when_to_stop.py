"""lmod04 · When to Stop and What to Keep  (medium · 15 min)

Lesson: The training loop, line by line (learn/19_training)
Kind: write it yourself.

Problem
-------
`val_losses[e]` is the validation loss after epoch e, counted from 0. Decide when training stops and which epoch's model
to keep.

An epoch **counts** as an improvement if its loss is lower than the loss of the last epoch that counted by **more than**
`min_gain`. Epoch 0 always counts. Training stops right after the `patience`-th epoch in a row that did not count. Later
epochs are never run, so what the list says about them must not matter.

Return a tuple `(last, keep)`:

  * `last`: the last epoch that is run. If the rule never stops the training, that is the last epoch of the list.
  * `keep`: among the epochs that were run, the one with the lowest loss, and the earliest of them if several are equally
    low. It need not be an epoch that counted.

Examples
--------
    stop_and_keep([5, 4, 3, 3.5, 3.25, 1], patience=2, min_gain=0)      ->  (4, 2)
        Epochs 3 and 4 do not count. Training stops after epoch 4 and never sees the 1.
    stop_and_keep([5, 4, 3.75, 3.5, 1], patience=2, min_gain=0.5)       ->  (3, 3)
        3.75 and 3.5 are not more than 0.5 below 4. Epoch 3 did not count and still has the lowest loss so far.
    stop_and_keep([5, 4, 3], patience=2, min_gain=0)                    ->  (2, 2)

Constraints
-----------
The list has at least one entry, `patience` is at least 1 and `min_gain` is at least 0. The first loss is an ordinary
number. Later ones may be `float("nan")`, if training went wrong: such an epoch never counts and is never kept.

Aim for
-------
One pass and a few variables. In real training the losses arrive one at a time, so do not look ahead.
"""

from __future__ import annotations


def stop_and_keep(val_losses: list[float], patience: int, min_gain: float) -> tuple[int, int]:
    # TODO: your code here
    raise NotImplementedError
