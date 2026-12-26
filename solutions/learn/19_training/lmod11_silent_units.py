"""lmod11 · How Much Does Each ReLU Switch Off?  (easy · 10 min)

Lesson: Training under limits (learn/19_training)
Kind: complete the missing lines.

Problem
-------
A ReLU replaces every negative number by 0. If nearly all outputs of a ReLU are 0, most of the layer before it does no
work. Measure this in a model that you did not write and must not change.

`zero_shares(model, batches)` runs the model on every tensor of the list `batches` and returns a dict: for every
`nn.ReLU` inside the model, its name (as in `model.named_modules()`) and the share of its output numbers that are
exactly 0, counted over all batches together. The batches may have different sizes.

  * A ReLU that runs several times in one forward pass counts every time.
  * A ReLU that never runs is left out of the dict.
  * Afterwards the model carries no hook of yours, also when one of the batches made the model raise an error (the error
    goes on to the caller). Hooks that somebody else registered stay.
  * The mode of the model (train or eval) is the caller's choice: leave it alone.

Examples
--------
    model = nn.Sequential(nn.Identity(), nn.ReLU())
    zero_shares(model, [torch.tensor([[1.0, -2.0], [-3.0, -4.0]])])          ->  {"1": 0.75}
    zero_shares(model, [torch.tensor([[1.0, -2.0], [-3.0, -4.0]]),
                        torch.tensor([[5.0, 6.0]])])                         ->  {"1": 0.5}      3 of 6 numbers

Aim for
-------
One hook function for all layers. It keeps two whole numbers per ReLU and no tensor.
"""

from __future__ import annotations

import torch
from torch import nn

# >>> HIDE
HINTS = [
    "The hook is called with the module that has just run, so `names[module]` tells you which counters to change.",
    "`(output == 0).sum()` counts the zeros and `output.numel()` all numbers. Turn the first into a plain int with `int(...)`.",
    "`module.register_forward_hook(count)` returns a handle. Collect the handles in a list: one per key of `names`.",
    "In `finally`: call `remove()` on every handle in the list. `finally` runs after an error too.",
]
# <<< HIDE


def zero_shares(model: nn.Module, batches: list[torch.Tensor]) -> dict[str, float]:
    names = {module: name for name, module in model.named_modules() if isinstance(module, nn.ReLU)}
    zeros = {name: 0 for name in names.values()}  # output numbers that are 0, for each ReLU
    total = {name: 0 for name in names.values()}  # all output numbers, for each ReLU

    def count(module: nn.Module, inputs: tuple, output: torch.Tensor) -> None:
        # 1. look: add what this output holds to the two counters of this module
        # >>> SOLUTION
        name = names[module]
        zeros[name] += int((output == 0).sum())
        total[name] += output.numel()
        # <<< SOLUTION

    handles = []
    try:
        # 2. attach `count` to every ReLU and keep the handles
        # >>> SOLUTION
        for module in names:
            handles.append(module.register_forward_hook(count))
        # <<< SOLUTION
        with torch.no_grad():
            for x in batches:
                model(x)
    finally:
        # 3. take every hook off again, whatever happened above
        # >>> SOLUTION
        for handle in handles:
            handle.remove()
        # <<< SOLUTION
    return {name: zeros[name] / total[name] for name in total if total[name] > 0}


# >>> HIDE
# Notes
# -----
# Cost: one forward pass per batch, plus one comparison per output number. Memory: two ints per ReLU, however many batches
#   there are. A list of all outputs would give the same answer and could fill the memory.
# The twist: shares of batches of different sizes cannot be averaged. 3 of 4 and 0 of 2 make 3 of 6, not (0.75 + 0) / 2.
#   Add up the counts and divide once at the end, as for any metric over uneven batches.
# No detach and no clone here, because nothing of the output is kept: the counting is finished before the next layer runs.
#   As soon as you store the output itself, you need both.
# Why a dict from module to name: one function serves all layers, because the hook is told which module has run. A shared
#   ReLU appears once in named_modules(), under its first name, and its hook runs at every use.
# Without `finally`, an error in the model would leave the hooks in place, and the next measurement would count twice.
# What to do with the result: a share near 1 in training mode points to a learning rate that was too high or a bias that has
#   drifted far below 0. A single unit that is 0 for every input receives no gradient any more ("dead"). To find those,
#   count per unit and not per layer.
# <<< HIDE
