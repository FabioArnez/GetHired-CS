"""latt11 · Keep What Comes Near the Best  (easy · 8 min)

Lesson: Choosing the next token (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
Before a token is drawn, the tail of its distribution is cut off. This rule measures every token against the best one: a
token is kept if its probability is at least `ratio` times the largest probability of its row. With ratio = 0.1, everything
that is at least a tenth as probable as the best token stays.

`p` has shape (batch, vocab). Every row holds the probabilities for one text and adds up to 1. Return a tensor of the same
shape: 0 for the tokens that are cut off, and the others shared out again, so that every row adds up to 1.

Examples
--------
    near_the_best([[0.5, 0.25, 0.125, 0.125]], ratio=0.5)   ->  [[0.6667, 0.3333, 0., 0.]]
        (the limit is 0.25: two tokens stay, and they add up to 0.75)
    near_the_best([[0.5, 0.25, 0.125, 0.125]], ratio=0.75)  ->  [[1., 0., 0., 0.]]
    near_the_best([[0.25, 0.25, 0.25, 0.25]], ratio=0.75)   ->  unchanged: all four are as good as the best

Shapes
------
    p (batch, vocab) float, ratio a number above 0 and at most 1  ->  (batch, vocab)

Aim for
-------
No loop over texts or tokens. Every row has a limit of its own.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "The best token of every row: `p.amax(dim=1, keepdim=True)` has shape (batch, 1) and stretches over the row.",
    "`keep` is a comparison: p against ratio times the row's largest value. A token exactly at the limit stays.",
    "Multiplying by a mask of True and False puts a 0 where it is False.",
    "Divide every row by the sum of what is left in it, with `keepdim=True`.",
]
# <<< HIDE


def near_the_best(p: torch.Tensor, ratio: float) -> torch.Tensor:
    # 1. which tokens stay: a mask of True and False, shape (batch, vocab)
    # >>> SOLUTION
    keep = p >= ratio * p.amax(dim=1, keepdim=True)  # (batch, vocab) against (batch, 1)
    # <<< SOLUTION
    # 2. cut off the others and share out again
    # >>> SOLUTION
    left = p * keep  # (batch, vocab), 0 where a token was cut off
    return left / left.sum(dim=1, keepdim=True)  # the sum is above 0: the best token always stays
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * vocab), without any sorting. The cuts by number and by share both need the tokens in order.
# This rule is known as min-p. Like the cut by share it adapts: a sure model keeps one or two tokens, an unsure one many.
# At least one token stays in every row, because the best one is `ratio` times itself or more. So there is no division by 0.
# The same rule on raw scores needs no softmax at all. p_i / p_best = exp(z_i - z_best), so the condition is
#   z_i >= z_best + log(ratio): a limit at a fixed distance below the best score.
# Pitfalls: without keepdim the limits have shape (batch,) and meet the vocab axis; leaving out step 2 gives rows that add up
#   to less than 1 (torch.multinomial does not mind, a loss or a comparison with other probabilities does).
# <<< HIDE
