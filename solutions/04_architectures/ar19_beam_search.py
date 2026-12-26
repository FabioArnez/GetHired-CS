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

# >>> HIDE
HINTS = [
    "Keep two lists: live hypotheses (tokens, raw score) and finished ones (tokens, normalised score). At step t "
    "build torch.tensor([[bos] + toks for toks in live_tokens]) -> (N, t) and call step_logprobs once.",
    "Score every extension at once: cand = live_scores[:, None] + logp, shape (N, V). Flatten it and take a top-k; "
    "flat index i came from parent i // V and token i % V. All candidates have length t, so raw scores rank them "
    "exactly like normalised scores.",
    "Walk the top candidates best first, with their rank. At most N <= beam_size of them end in eos (one per "
    "parent), so the top 2 * beam_size always contain enough non-eos ones. eos with rank < beam_size -> finished "
    "with score raw / lp(t); non-eos -> the next beam, until it holds beam_size hypotheses.",
    "After the step: if t == max_len, finish every live hypothesis with score raw / lp(max_len) and stop. Else stop "
    "if finished and max(live raw) / lp(max_len) <= max(finished score). Finally sort finished by score, best first, "
    "and return the first beam_size entries.",
]
# <<< HIDE


def gnmt_length_penalty(length: int, alpha: float) -> float:
    # >>> SOLUTION
    return ((5.0 + length) / 6.0) ** alpha
    # <<< SOLUTION


def beam_search(
    step_logprobs: Callable[[torch.Tensor], torch.Tensor],
    bos: int,
    eos: int,
    beam_size: int,
    max_len: int,
    length_penalty: float = 0.0,
) -> list[tuple[list[int], float]]:
    # >>> SOLUTION
    if beam_size < 1 or max_len < 1:
        raise ValueError("beam_size and max_len must be >= 1")
    alpha = length_penalty
    lp_max = gnmt_length_penalty(max_len, alpha)  # largest divisor any hypothesis can get (alpha >= 0)

    live_tokens: list[list[int]] = [[]]  # generated tokens of each live hypothesis (bos not included)
    # Accumulate in float64: a sum of many float32 log-probs loses digits that decide close rankings.
    live_scores = torch.zeros(1, dtype=torch.float64)  # (N,) raw scores
    finished: list[tuple[list[int], float]] = []

    with torch.no_grad():
        for t in range(1, max_len + 1):
            prefixes = torch.tensor([[bos] + toks for toks in live_tokens], dtype=torch.long)  # (N, t)
            logp = step_logprobs(prefixes).to(torch.float64)  # (N, V): ONE batched model call per step
            V = logp.shape[-1]
            cand = (live_scores[:, None] + logp).flatten()  # (N * V,) raw scores of every extension

            # At most N <= beam_size candidates end in eos (one per parent), so the best 2 * beam_size
            # always contain beam_size non-eos ones (or all candidates, if there are fewer).
            k = min(2 * beam_size, cand.numel())
            top_scores, top_idx = cand.topk(k)  # sorted, best first

            new_tokens: list[list[int]] = []
            new_scores: list[float] = []
            for rank, (raw, idx) in enumerate(zip(top_scores.tolist(), top_idx.tolist())):
                parent, tok = divmod(idx, V)  # flat index -> (which hypothesis, which token)
                seq = live_tokens[parent] + [tok]
                if tok == eos:
                    if rank < beam_size:  # finished only if it would have made the beam
                        finished.append((seq, raw / gnmt_length_penalty(t, alpha)))
                else:
                    new_tokens.append(seq)
                    new_scores.append(raw)
                    if len(new_tokens) == beam_size:  # later ranks are >= beam_size: no more finishers
                        break

            if not new_tokens:  # only possible when eos is the whole vocabulary
                break
            live_tokens = new_tokens
            live_scores = torch.tensor(new_scores, dtype=torch.float64)

            if t == max_len:  # out of budget: keep the unfinished hypotheses as they are
                finished.extend((toks, raw / lp_max) for toks, raw in zip(live_tokens, new_scores))
                break
            # Early stop: raw scores only go down (log-probs <= 0) and s / lp(L) <= s / lp(max_len) for
            # s <= 0, so max(live raw) / lp(max_len) bounds every score a live hypothesis can still reach.
            if finished and max(new_scores) / lp_max <= max(score for _, score in finished):
                break

    finished.sort(key=lambda h: h[1], reverse=True)
    return finished[:beam_size]  # the n-best list: at most beam_size hypotheses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: max_len steps, each ONE model call on N <= beam_size prefixes plus O(beam_size * V) work to score
#   the candidates and O(beam_size * V) for the top-k (a full sort would be O(BV log BV)). Without a KV cache
#   each call re-reads the whole prefix, so the model work is quadratic in the length; with a cache (ar09) you
#   must REORDER it every step: cache = cache[parent_idx], because the new beam's rows descend from arbitrary
#   old rows (and a parent can have several children). Forgetting this reorder is the classic beam-search bug.
# * Why rank by raw score inside a step: every candidate has the same length t, so lp(t) is a common positive
#   factor. Normalisation only matters when comparing hypotheses of DIFFERENT lengths: finished ones against
#   each other and against what the live ones might still reach.
# * Why the length penalty exists: every token adds a log-prob <= 0, so raw scores favour short outputs. With
#   big beams, exact-ish search often returns very short or even empty translations ("beam search curse";
#   Koehn & Knowles 2017; Stahlberg & Byrne 2019 found the empty string is often the model's mode). GNMT's lp
#   (alpha = 0.6 is a common default) divides that bias away. HF's `length_penalty` uses score / len**alpha, and
#   fairseq's `lenpen` is similar: same idea, different formula, so scores are not comparable across libraries.
# * The stopping rule: this one is exact for the top hypothesis (nothing that could beat the best finished
#   one is thrown away). Libraries offer cheaper variants: stop once beam_size hypotheses have finished
#   (HF early_stopping=True), or a heuristic bound that divides by the CURRENT length instead of the maximum
#   (HF early_stopping=False, the default); HF "never" is the exact rule. With alpha = 0 the exact rule reduces
#   to "best finished >= best live raw score".
# * Common bugs: letting finished hypotheses keep growing past eos; letting the beam shrink when some
#   hypotheses finish (fewer live rows -> worse search); putting EVERY eos extension into finished (then
#   beam_size = 1 is no longer greedy); comparing hypotheses of different lengths by raw score; mixing up
#   idx // V and idx % V; counting bos in the length; forgetting the unfinished hypotheses at max_len;
#   returning every finished hypothesis instead of the beam_size best.
# * Beam search vs sampling: beam search approximates the MODE, argmax_y p(y | x). That suits low-entropy
#   tasks with one right answer (translation, speech recognition, short structured outputs, constrained
#   decoding). For open-ended text the mode is bland and repetitive (Holtzman et al. 2020, "neural text
#   degeneration"): human text is not the most likely text, so chat models sample with temperature / top-p
#   (ar10). Beam search also costs beam_size times the compute and KV-cache memory.
# * Diverse beam search (Vijayakumar et al. 2018): beam hypotheses tend to differ only in the last few tokens.
#   Split the beam into G groups and decode them one after another at each step; group g adds a penalty
#   -lambda * (dissimilarity term, e.g. how often each token was already chosen by groups < g at this step)
#   to its candidate scores. Alternatives: no-repeat n-gram blocking, and stochastic beam search (Kool et al.
#   2019), which samples k sequences without replacement with the Gumbel-top-k trick.
# * Follow-ups interviewers ask:
#   - Batch of B prompts? Keep (B * beam, t) rows, view the candidate scores as (B, beam * V) and top-k per
#     prompt; keep a finished list and a done flag per prompt; pad finished prompts.
#   - Is beam search exact? No: for an autoregressive model the best sequence need not have the best prefix.
#     Viterbi is exact only for Markov models (e.g. an HMM or a CRF with a first-order state).
#   - Does a bigger beam always help? It finds higher-scoring sequences, but not always better outputs:
#     the curse above, and the model's probabilities are miscalibrated far from the training distribution.
#   - Test-time compute: step-level beam search guided by a reward model (keep the k best partial reasoning
#     chains) is the same algorithm with a different score.
# * Related: ar10 (sampling and greedy decoding), ar09 (KV cache), ar05 (tiny GPT: a real step_logprobs),
#   alg47 (k-th largest: the heap view of top-k).
# <<< HIDE
