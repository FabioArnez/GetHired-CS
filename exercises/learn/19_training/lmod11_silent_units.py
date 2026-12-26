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


def zero_shares(model: nn.Module, batches: list[torch.Tensor]) -> dict[str, float]:
    names = {module: name for name, module in model.named_modules() if isinstance(module, nn.ReLU)}
    zeros = {name: 0 for name in names.values()}  # output numbers that are 0, for each ReLU
    total = {name: 0 for name in names.values()}  # all output numbers, for each ReLU

    def count(module: nn.Module, inputs: tuple, output: torch.Tensor) -> None:
        # 1. look: add what this output holds to the two counters of this module
        # TODO: your code here
        raise NotImplementedError

    handles = []
    try:
        # 2. attach `count` to every ReLU and keep the handles
        # TODO: your code here
        raise NotImplementedError
        with torch.no_grad():
            for x in batches:
                model(x)
    finally:
        # 3. take every hook off again, whatever happened above
        # TODO: your code here
        raise NotImplementedError
    return {name: zeros[name] / total[name] for name in total if total[name] > 0}
