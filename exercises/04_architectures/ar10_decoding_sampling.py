"""ar10 · Decoding: Greedy, Temperature, Top-k, Top-p  (medium · 30 min)

Skills: sort / cumsum / gather, masking with -inf, torch.multinomial     Similar: HF generate(), nanoGPT
Why it matters: LLM teams expect you to write the sampling loop from memory and to explain what
temperature, top-k and nucleus (top-p) sampling do to the next-token distribution. The top-p mask is
also a compact test of sort / cumsum / gather bookkeeping on batched tensors.

Problem
-------
The filters and the sampler take next-token logits of shape (B, V) (B sequences, vocabulary size V)
and treat every row independently. They must not modify their input in place.

  * `top_k_filter(logits, k) -> (B, V)`: keep the k largest logits of each row and set every other
    entry to -inf. Ties: keep every entry whose logit is >= the k-th largest value of its row, so a
    tie at the boundary can keep more than k entries. If k >= V, return the logits unchanged.

  * `top_p_filter(logits, p) -> (B, V)`: nucleus filtering. Rank the tokens of a row by probability
    (softmax of the row), most likely first, and keep the smallest prefix of that ranking whose total
    probability is >= p; set every other entry to -inf. The most likely token is always kept, even
    for a tiny p. Ties: every token whose logit equals the smallest kept logit is kept as well, so
    the result never depends on how the sort orders equal values. If p >= 1, return the logits
    unchanged.

  * `sample_next(logits, temperature=1.0, top_k=None, top_p=None, generator=None) -> (B,) int64`:
      - temperature == 0 means greedy decoding: return the argmax of each row (the filters do not
        matter then).
      - otherwise: divide the logits by the temperature, then apply top-k (if top_k is not None),
        then top-p (if top_p is not None), then draw one token per row from the softmax of the
        result. Pass `generator` to the sampling call (torch.multinomial takes a `generator=`
        argument) so that runs are reproducible.

  * `generate(step_fn, prompt, max_new_tokens, temperature=1.0, top_k=None, top_p=None,
    generator=None) -> (B, T0 + max_new_tokens) int64`: autoregressive decoding.
      - prompt: (B, T0) int64 token ids.
      - step_fn(tokens) takes every token so far, (B, T), and returns next-token logits (B, V).
      - Call step_fn once per new token, sample with `sample_next`, append, repeat. The output is
        the prompt followed by the new tokens. No gradients are needed.

Examples
--------
    logits = torch.tensor([[1.0, 3.0, 2.0, 0.0]])
    top_k_filter(logits, 2)            ->  [[-inf, 3.0, 2.0, -inf]]
    sample_next(logits, temperature=0) ->  tensor([1])

    probs = [0.5, 0.3, 0.15, 0.05];  logits = log(probs)
    top_p_filter(logits, 0.7)   keeps tokens 0, 1       (0.5 < 0.7, then 0.5 + 0.3 = 0.8 >= 0.7)
    top_p_filter(logits, 0.85)  keeps tokens 0, 1, 2
    top_p_filter(logits, 0.1)   keeps token 0 only

    probs = [0.4, 0.2, 0.2, 0.2],  p = 0.5:  0.4 + 0.2 already reaches 0.5, but the three 0.2 tokens
    are tied, so all four tokens are kept.

Shapes
------
    logits (B, V) float    ->  filtered logits (B, V);  sampled ids (B,) int64
    prompt (B, T0) int64   ->  generate output (B, T0 + max_new_tokens) int64

Aim for
-------
No Python loops over the batch or the vocabulary (the loop over new tokens in generate is expected).
Say out loud why you filter with -inf on the logits instead of zeroing probabilities: the softmax
after the filter renormalises the surviving tokens for free.
"""

from __future__ import annotations

from typing import Callable

import torch


def top_k_filter(logits: torch.Tensor, k: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def top_p_filter(logits: torch.Tensor, p: float) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sample_next(
    logits: torch.Tensor,
    temperature: float = 1.0,
    top_k: int | None = None,
    top_p: float | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def generate(
    step_fn: Callable[[torch.Tensor], torch.Tensor],
    prompt: torch.Tensor,
    max_new_tokens: int,
    temperature: float = 1.0,
    top_k: int | None = None,
    top_p: float | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
