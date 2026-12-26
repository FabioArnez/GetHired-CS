"""lgen10 · Walk Back Along the Line  (medium · 15 min)

Lesson: Learning to remove noise (learn/21_model_families)
Kind: write it yourself.

Problem
-------
A network was trained on mixtures along a straight line, with a time t from 0 (the picture) to 1 (pure noise):

    mixed = (1 - t) * picture + t * noise

Given a mixture and its time, `model(mixed, t)` returns its guess of the direction `noise - picture`, in the shape of
`mixed`. It wants the times as a float tensor of shape (batch,), one for each picture.

`start` is a batch of mixtures at the time times[0]. `times` is a list of falling numbers, for example
[1.0, 0.6, 0.3, 0.0]. Walk from each time to the next one. In each step, ask the model once, at the time where you ARE,
and move the mixture to the next time as if the guessed direction held for the whole step.

Return a pair:

  * final: the mixture at times[-1], in the shape of `start`;
  * guesses: for each step, the clean picture (time 0) that the model's answer in this step implies. Shape
    (steps, batch, ...), first step first, with steps = len(times) - 1.

Nothing may be recorded for a backward pass, and `start` must not be changed.

Examples
--------
    One picture with the value 2 and the noise -1: the direction is -3. With a model that knows it,

    walk_back(model, start=[[-1.]], times=[1.0, 0.5, 0.0])  ->  final [[2.]],  guesses [[[2.]], [[2.]]]
        on the way the mixture is -1, then 0.5, then 2

    With a model that always answers 1 and the same start:  final [[-2.]],  guesses [[[-2.]], [[-2.]]]

Shapes
------
    start (batch, ...) float  ->  final (batch, ...), guesses (len(times) - 1, batch, ...)
    len(times) is at least 2. The last time need not be 0.

Aim for
-------
One loop over the steps, and as many calls of the model as there are steps. Say first how the mixture changes when t
falls by 0.25.
"""

from __future__ import annotations

from typing import Callable

import torch


def walk_back(
    model: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    start: torch.Tensor,
    times: list[float],
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
