"""latt04 · Two Kinds of Heads  (medium · 15 min)

Lesson: Heads and masks (learn/20_transformers)
Kind: write it yourself.

Problem
-------
One sequence of T positions, several heads. `scores` has shape (heads, T, T): scores[h, i, j] is the score that head h
gives to position j when position i looks. Who may look at whom depends on three given tables, all of dtype bool:

  * `rule`, shape (T, T): rule[i, j] is True if position i may look at position j.
  * `strict`, shape (heads,): a head with True obeys `rule`. A head with False ignores it.
  * `real`, shape (T,): False for filler. No head may look at filler, whether it is strict or not.

There is one exception, and it is stronger than everything above: **every position may always look at itself**, in every
head, also if it is filler or if `rule` forbids it.

Return the shares, shape (heads, T, T): for every head and every looking position, the softmax of its scores over the
positions it may look at, and exactly 0 for all others. Do not change the inputs.

Example
-------
    scores = zeros of shape (2, 3, 3), so all allowed positions get equal shares
    rule   = [[True,  False, False],         look back only
              [True,  True,  False],
              [True,  True,  True ]]
    strict = [True, False]
    real   = [False, True, True]             position 0 is filler

    shares(scores, rule, strict, real)
        ->  [[[1, 0, 0], [0, 1,   0  ], [0, 1/2, 1/2]],        head 0 is strict
             [[1/3, 1/3, 1/3], [0, 1/2, 1/2], [0, 1/2, 1/2]]]  head 1 is not

Constraints
-----------
heads and T are at least 1, and the scores are finite. Do not loop over heads or positions.

Aim for
-------
O(heads * T * T) time. First build one table `allowed` of shape (heads, T, T). For each of the rules say which axes it
depends on, and whether it is joined with "and" or with "or".
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Write the condition for one cell in words: ((the rule allows it OR the head is not strict) AND j is real) OR i is j.",
    "`strict` depends on the head only. To meet (heads, T, T) it needs the shape (heads, 1, 1): `strict[:, None, None]`.",
    "`real` depends on the column, which is the last axis, so it fits as it is. The exception is the diagonal: "
    "`torch.eye(T, dtype=torch.bool)`.",
    "Then put minus infinity where `~allowed` is True, and take the softmax over the positions looked at, the last axis.",
]
# <<< HIDE


def shares(scores: torch.Tensor, rule: torch.Tensor, strict: torch.Tensor, real: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    itself = torch.eye(scores.shape[-1], dtype=torch.bool, device=scores.device)  # (T, T)
    obeyed = rule | ~strict[:, None, None]  # (T, T) with (heads, 1, 1) -> (heads, T, T)
    allowed = (obeyed & real) | itself  # real (T,) lies along the columns; the exception comes last
    return scores.masked_fill(~allowed, float("-inf")).softmax(dim=-1)  # every row adds up to 1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(heads * T * T) time and memory, like the scores themselves.
# The twist: not every rule is joined with "and". Rules that all have to hold are joined with &, an exemption from a rule
#   with |, and the order matters: with the exception before `& real`, filler could not look at itself, its row would be
#   empty in every strict head that looks back only, and its shares would be nan.
# Letting every position look at itself is one of the two usual repairs for empty rows. The other one replaces the shares
#   of an empty row by 0 after the softmax. Here no row can be empty, so nothing has to be repaired.
# Shapes: every mask has the full length on the axes that its rule depends on and the length 1 (or no axis) elsewhere.
#   With a batch, `real` would have the shape (batch, T) and need two new axes, one for the heads and one for the rows.
# Different masks for different heads are used in practice: some heads see a short window and some the whole sequence.
# <<< HIDE
