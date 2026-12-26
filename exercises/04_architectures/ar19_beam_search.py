"""ar19 · Beam Search Decoding  (medium · 35 min)

Skills: top-k over a flattened (beam x vocab) grid, length normalisation     Similar: HF generate(num_beams=k), GNMT
Why it matters: "write beam search" is prep-book canon for LLM coding rounds (your interview bank lists
it under ML coding as generic canon, not as a reported company question) and the natural follow-up to
sampling (ar10). It tests index bookkeeping, finished-hypothesis handling and a stopping rule you can justify.

Problem
-------
A language model is given as a function

    step_logprobs(prefixes: LongTensor (N, t)) -> Tensor (N, V)

Row i of `prefixes` is one sequence so far and starts with `bos`. Row i of the result holds the
log-probabilities of the next token over a vocabulary of V ids: every entry is <= 0 and each row
sums to 1 after exp. Implement:

  * `gnmt_length_penalty(length, alpha) -> float`: the GNMT length penalty
        lp(length) = ((5 + length) / 6) ** alpha
    (alpha = 0 gives 1; lp(1) = 1 for every alpha).

  * `beam_search(step_logprobs, bos, eos, beam_size, max_len, length_penalty=0.0)
        -> list[tuple[list[int], float]]`

A hypothesis has
  - tokens: the GENERATED ids as a list of ints, without bos. A finished hypothesis ends with eos
    (included in the list and in its length).
  - raw score: the sum of the log-probs of its tokens.
  - score: raw / lp(len(tokens)) with alpha = length_penalty (alpha >= 0). With alpha = 0 it is the raw score.

The algorithm (the tests check all of it, so follow it exactly). Start with one live hypothesis with no
tokens and raw score 0, and an empty `finished` list. For t = 1, 2, ..., max_len:
  1. Call step_logprobs ONCE, on every live prefix [bos] + tokens stacked into an (N, t) LongTensor.
  2. Candidates: every live hypothesis extended by every token id, N * V of them, with
     raw score = parent raw score + log-prob of the new token. Rank them by raw score, best first.
     (They all have length t, so this is also the ranking by normalised score.)
  3. A candidate ending in eos goes to `finished` (with score raw / lp(t)) if it ranks among the first
     beam_size candidates, and is dropped otherwise. The new live beam is made of the beam_size best
     candidates that do NOT end in eos (fewer if there are not that many), so the beam stays full even
     when some hypotheses finish. A live hypothesis never contains eos.
  4. If no live hypothesis is left, stop. If t == max_len, move every live hypothesis to `finished` as it
     is (no eos, score raw / lp(max_len)) and stop.
  5. Early stopping: otherwise, stop (dropping the live hypotheses) when `finished` is non-empty and no
     live hypothesis can still beat its best entry, i.e. when
         best finished score >= (best live raw score) / lp(max_len).
Return the n-best list: the beam_size best entries of `finished` (all of them if there are fewer), sorted by
score, best first, each score a Python float. The order of exactly equal scores is not tested.
Raise ValueError if beam_size < 1 or max_len < 1.

Examples
--------
A toy model with bos = 0, eos = 1 and V = 3. Next-token probabilities after each prefix:
    [0]           ->  token 0: 0.05   token 1 (eos): 0.40   token 2: 0.55
    [0, 2]        ->  token 0: 0.05   token 1 (eos): 0.15   token 2: 0.80
    [0, 2, 2]     ->  token 0: 0.05   token 1 (eos): 0.75   token 2: 0.20
    any other     ->  token 0: 0.20   token 1 (eos): 0.50   token 2: 0.30

    beam_search(lm, bos=0, eos=1, beam_size=3, max_len=3)
      step 1: candidates [2] -0.598, [1] -0.916, [0] -2.996. [1] ends in eos and ranks among the first 3,
              so it is finished. Live beam: [2], [0] (only two candidates without eos exist).
      step 2: the first 3 candidates are [2, 2] -0.821, [2, 1] -2.495, [2, 0] -3.594. [2, 1] is finished;
              the beam is refilled from further down: [2, 2], [2, 0], [0, 2] -4.200. The eos candidate
              [0, 1] -3.689 ranks 4th, so it is dropped.
      step 3 = max_len: [2, 2, 1] -1.109 is finished, then the live [2, 2, 2] -2.430, [2, 2, 0] -3.817 and
              [2, 0, 2] -4.798 are finished without eos.
      ->  [([1], -0.916), ([2, 2, 1], -1.109), ([2, 2, 2], -2.430)]

    beam_search(lm, bos=0, eos=1, beam_size=3, max_len=3, length_penalty=1.0)
      ->  [([2, 2, 1], -0.831), ([1], -0.916), ([2, 2, 2], -1.823)]
          The length penalty changes the winner: -1.109 / lp(3) = -1.109 / (8/6) = -0.831 > -0.916.

    beam_search(lm, bos=0, eos=1, beam_size=3, max_len=5)
      ->  [([1], -0.916), ([2, 2, 1], -1.109), ([2, 1], -2.495)]
          Early stop after step 3 (3 model calls, not 5): the best live raw score, -2.430, cannot beat
          the finished -0.916, so the live hypotheses are dropped.

Shapes
------
    prefixes (N, t) int64, 1 <= N <= beam_size, column 0 = bos   ->   log-probs (N, V) float

Aim for
-------
One step_logprobs call per step (the tests count them). Score all N * V candidates with one tensor
operation and select with a top-k over the flattened scores; Python loops only over the steps and over
the few selected candidates. Say out loud why the early-stopping bound is safe (log-probs are <= 0, so a
raw score can only go down; with alpha >= 0 the largest possible divisor is lp(max_len)) and why beam_size = 1
with alpha = 0 is exactly greedy decoding.
"""

from __future__ import annotations

from typing import Callable

import torch


def gnmt_length_penalty(length: int, alpha: float) -> float:
    # TODO: your code here
    raise NotImplementedError


def beam_search(
    step_logprobs: Callable[[torch.Tensor], torch.Tensor],
    bos: int,
    eos: int,
    beam_size: int,
    max_len: int,
    length_penalty: float = 0.0,
) -> list[tuple[list[int], float]]:
    # TODO: your code here
    raise NotImplementedError
