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

# >>> HIDE
HINTS = [
    "The mixture is a straight line in t whose slope is the direction. How does a line change when t goes from `now` to "
    "`after`?",
    "x + (after - now) * direction. `after` is smaller than `now`, so this goes against the direction.",
    "The clean picture is the same line, followed all the way to time 0: x - now * direction. Work it out before you "
    "move x.",
    "Pair up the times with zip(times, times[1:]), make the tensor of times with torch.full((batch,), now), put the "
    "loop under torch.no_grad(), and end with torch.stack(guesses).",
]
# <<< HIDE


def walk_back(
    model: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    start: torch.Tensor,
    times: list[float],
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    x = start
    guesses = []
    with torch.no_grad():
        for now, after in zip(times, times[1:]):
            t = torch.full((start.shape[0],), now, dtype=start.dtype)  # (batch,): all pictures are at the same time
            direction = model(x, t)  # (batch, ...)
            guesses.append(x - now * direction)  # follow the line all the way to time 0
            x = x + (after - now) * direction  # a new tensor: start stays as it is
    return x, torch.stack(guesses)  # (batch, ...), (steps, batch, ...)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: one pass through the network per step; the arithmetic between the passes costs next to nothing.
# The twist: one answer of the model is used twice, for a small move and for a look at the end of the line. The guesses
#   show how the picture emerges: the first ones are blurred averages, the later ones commit to one picture. When the
#   last time is 0, the last guess and the final mixture are the same.
# If the model knew the true direction of every single pair, one step would be enough, whatever the times. A trained
#   model answers with the average direction of all pairs that could lie behind the mixture. That average changes along
#   the way, so the path bends, and small steps follow a bent path better.
# This is Euler's method for a differential equation. Better methods ask the model twice per step (at both ends) and
#   get away with fewer steps in all.
# Pitfalls: asking the model at the next time instead of the present one; `x += ...`, which writes into start; an integer
#   tensor of times, in which 0.6 becomes 0; keeping the record of every step, which fills the memory for a large network.
# No fresh noise is added here, so start decides the result. Two runs with the same start give the same pictures.
# Related: ar15 (the classic recipe, with squared factors and fresh noise), lgen09 (the loss that trains such a model).
# <<< HIDE
