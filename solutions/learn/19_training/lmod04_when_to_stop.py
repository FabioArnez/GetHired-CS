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

# >>> HIDE
HINTS = [
    "Two questions, two memories: the loss of the last epoch that counted, and the lowest loss seen so far.",
    "Walk through the epochs and keep a number `waited`: it goes back to 0 when an epoch counts and grows by 1 when not.",
    "Counting: `loss < reference - min_gain`. Keeping: `loss < val_losses[keep]`. Neither is true for nan.",
    "Return as soon as `waited == patience`, after you have checked whether this epoch is the one to keep.",
]
# <<< HIDE


def stop_and_keep(val_losses: list[float], patience: int, min_gain: float) -> tuple[int, int]:
    # >>> SOLUTION
    reference = val_losses[0]  # the loss of the last epoch that counted
    keep = 0  # the epoch with the lowest loss so far
    waited = 0  # epochs in a row that did not count
    for epoch in range(1, len(val_losses)):
        loss = val_losses[epoch]
        if loss < val_losses[keep]:  # strictly lower: the earliest of equals stays, and nan is never lower
            keep = epoch
        if loss < reference - min_gain:
            reference, waited = loss, 0
        else:
            waited += 1
            if waited == patience:
                return epoch, keep
    return len(val_losses) - 1, keep
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: the bar for "still improving" and the best model are different things. With one memory for both, many small
#   improvements either never add up to one that counts (if the bar moves with every new low), or the best model is lost
#   (if only epochs that count are kept).
# Example: 4, 3.75, 3.5, 3.25 with min_gain 0.5. The bar stays at 4, so 3.25 counts: slow progress is progress.
# nan: every comparison with nan is False, so `<` does the right thing. `not (loss >= best)` or min() over the list would not.
# In a training script, "keep" means a copy: copy.deepcopy(model.state_dict()) at the moment of the new low. The state dict
#   itself holds the live tensors, which training goes on changing.
# The validation loss at the kept epoch is a little too good, because it was chosen for being low. Report the final result
#   on test data that played no part in the choice.
# Cost: O(1) work and memory per epoch.
# <<< HIDE
