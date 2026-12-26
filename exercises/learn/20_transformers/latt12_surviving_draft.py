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


def check_draft(scores: torch.Tensor, draft: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
