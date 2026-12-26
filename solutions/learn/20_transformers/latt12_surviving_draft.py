"""latt12 · How Much of the Draft Survives?  (medium · 15 min)

Lesson: Choosing the next token (learn/20_transformers)
Kind: write it yourself.

Problem
-------
A small model has written a draft of k tokens for each of several texts. The large model has read every text together with
its draft, in one pass, and returned scores for k + 1 places. Both models always take the token with the highest score, so
nothing is random here.

  * `draft` has shape (batch, k): the proposed token ids.
  * `scores` has shape (batch, k + 1, vocab): `scores[b, i]` are the large model's scores for the token that follows text b
    and the first i tokens of its draft. So `scores[b, i]` judges `draft[b, i]`, and `scores[b, k]` is about the token after
    the whole draft.

The result must be exactly the text that the large model would have written alone. Go through a draft from left to right. As
long as a proposal is the large model's own choice, keep it. At the first one that is not, stop: this proposal and all that
follow are thrown away, and the large model's own choice for that place is taken. If the whole draft survives, take the large
model's choice for the place after it.

Return two tensors of shape (batch,), both int64: how many proposals are kept, and the one token that comes after them.

Examples
--------
    The large model's best tokens for the 4 places are 7, 2, 5, 9 (k = 3):

    draft [7, 2, 5]  ->  kept 3, next token 9
    draft [7, 4, 5]  ->  kept 1, next token 2      (the 5 agrees again, but it continues another text)
    draft [1, 2, 5]  ->  kept 0, next token 7

Constraints
-----------
k is at least 1, and no two scores of a place are equal.

Aim for
-------
No loop over texts or places. The rows stop at different places; find an operation along the row in which one False spoils
everything after it.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Start with the large model's own choice for every place: shape (batch, k + 1). The first k of them can be compared with "
    "the draft.",
    "Counting all agreements is wrong: [True, False, True] must count as 1. You need 'this one and all before it agree'.",
    "Write True and False as 1 and 0 and take a running product along the row, `cumprod(dim=1)`: 1, 0, 1 becomes 1, 0, 0. Its "
    "sum is the number of proposals kept.",
    "That number is also the place of the next token. One pick per row: `best.gather(1, kept[:, None])`, then drop the axis of "
    "length 1.",
]
# <<< HIDE


def check_draft(scores: torch.Tensor, draft: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    best = scores.argmax(dim=-1)  # (batch, k + 1): what the large model would write at each place
    agree = best[:, :-1] == draft  # (batch, k)
    kept = agree.long().cumprod(dim=1).sum(dim=1)  # (batch,): the length of the leading run of True
    following = best.gather(1, kept[:, None]).squeeze(1)  # (batch,): place `kept` always exists, because k + 1 were scored
    return kept, following
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * k * vocab) for the argmax, everything after it is O(batch * k).
# The twist is "leading": agreements after the first miss are worth nothing, because the scores there were computed for a text
#   that contains the wrong token.
# Why the result is exact: up to and including place `kept`, the large model has read only tokens it would have written itself.
#   So its choice there is the one it would have made alone. Each pass yields between 1 and k + 1 tokens.
# Other ways to the leading run: (~agree).long().cumsum(1) == 0 marks the same places; argmax of ~agree finds the first miss,
#   but returns 0 when there is none, so a full match needs a case of its own.
# With sampling in place of the best token, "agrees" becomes "accepted with probability min(1, p / q)", and the token after a
#   refusal is drawn from what is left of p. The bookkeeping (leading run, then one more token) stays the same.
# In a real system the rows of a batch now have different lengths, and what was stored for the refused tokens must be dropped.
# <<< HIDE
