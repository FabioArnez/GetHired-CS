"""lgen04 · One Expert per Token, with a Limit  (medium · 15 min)

Lesson: Gates: remembering and routing (learn/21_model_families)
Kind: write it yourself.

Problem
-------
`x` has shape (tokens, width). `experts` is a list of functions; each takes a tensor (n, width) and returns one of the same
shape. `scores` has shape (tokens, experts): how well each expert suits each token.

  * Every token chooses the one expert with the highest score.
  * An expert serves at most `capacity` tokens. If more have chosen it, it serves those that come first in `x`, and the
    others are turned away: they are not sent to another expert.
  * The output of a token that is served is what its expert returns for it, multiplied by the probability of that expert:
    the softmax of the token's scores over ALL experts.
  * The output of a token that is turned away is a row of zeros.

Return two tensors:

  * `out`, shape (tokens, width);
  * `load`, shape (experts,), int64: how many tokens each expert has served.

Call every expert at most once, with exactly the tokens it serves, in the order in which they stand in `x`. Do not call an
expert that has nothing to do.

Examples
--------
    x       = [[1, 2], [3, 4], [5, 6]]            3 tokens, width 2
    scores  = [[0, 0.1], [9, 0], [0, 0.1]]        2 experts
    experts = [lambda t: 10 * t, lambda t: -t]

    capacity=2  ->  load [1, 2]      expert 0 is called with [[3, 4]], expert 1 with [[1, 2], [5, 6]]
                    out  [[-0.52, -1.05], [30.0, 40.0], [-2.62, -3.15]]      (probabilities 0.525, 0.9999, 0.525)
    capacity=1  ->  load [1, 1]      token 2 is turned away, and out[2] is [0, 0]

Constraints
-----------
No token has two equal highest scores, and `capacity` is at least 1. `x` and `scores` are float tensors. Gradients have to
reach `scores` through `out`.

Aim for
-------
One loop over the experts and none over the tokens.
"""

from __future__ import annotations

from collections.abc import Callable

import torch

# >>> HIDE
HINTS = [
    "Work out the choice of every token first. Then turn the question around: which rows have chosen expert e?",
    "`torch.where(choice == e)[0]` gives these row numbers in ascending order. The limit is a slice of that list.",
    "`x[rows]` is the batch for the expert. Its result belongs into the same rows of an output that starts with zeros.",
    "The probability `chance[rows, e]` has shape (n,). It needs an axis of length 1 to be multiplied with (n, width).",
]
# <<< HIDE


def route(
    x: torch.Tensor,
    scores: torch.Tensor,
    experts: list[Callable[[torch.Tensor], torch.Tensor]],
    capacity: int,
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    choice = scores.argmax(dim=1)  # (tokens,): no gradient passes through a position
    chance = scores.softmax(dim=1)  # (tokens, experts): this is what the router learns from
    out = torch.zeros_like(x)  # (tokens, width)
    load = torch.zeros(len(experts), dtype=torch.int64)
    for e, expert in enumerate(experts):
        rows = torch.where(choice == e)[0][:capacity]  # (n,): the first ones, up to the limit
        if len(rows) == 0:
            continue
        out[rows] = chance[rows, e].unsqueeze(1) * expert(x[rows])  # (n, 1) * (n, width)
        load[e] = len(rows)
    return out, load
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Cost: every served token passes through one expert, however many there are. The loop over the experts is a loop over at most
#   a few dozen things; a loop over the tokens would call the experts with batches of 1.
# Why multiply by the probability: with a single expert, a softmax over the chosen scores is always 1, and the router would
#   get no gradient. The probability among all experts depends on every score of the token.
# The limit is not there for the mathematics. If the experts lie on different devices, every device has a buffer of fixed
#   size, and the fullest expert sets the pace for all. In a model, a token that is turned away is not lost: the layer sits
#   on a residual path, so the token goes on unchanged.
# With a limit, the output for one token depends on the tokens in front of it. That is why the limit is often raised, or
#   dropped, when the model is used.
# out[rows] = ... is safe here because every row occurs once. When a token goes to several experts, the results have to be
#   added up.
# <<< HIDE
