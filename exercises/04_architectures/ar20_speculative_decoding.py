"""ar20 · Speculative Decoding  (hard · 40 min)

Skills: rejection sampling, exactness proofs, torch.Generator           Similar: Leviathan et al. 2023; Chen et al. 2023
Why it matters: speculative decoding is the standard trick for cutting LLM serving latency, and "why is it
lossless?" is a recurring question in LLM-lab and inference-focused loops (it shows up in ML-quiz style
questions and in live-coding rounds for research-engineer roles; reports vary, so treat it as likely rather than certain).

Problem
-------
A cheap draft model proposes k tokens; the expensive target model scores all k positions in ONE forward pass and
we keep a prefix of the proposals so that the output is distributed EXACTLY as if the target had generated it.
Implement three functions (all probabilities are float tensors, rows sum to 1, dtype float32):

  * `residual_distribution(p, q) -> Tensor (V,)`
      normalize(max(0, p - q)) for two distributions p, q of shape (V,).
      If p == q (the residual is all zeros) return p.

  * `expected_acceptance(p, q) -> float`
      the probability that one draft token x ~ q is accepted: sum_x min(p(x), q(x)).

  * `speculative_step(p, q, draft_tokens, generator) -> list[int]`
      - q: (k, V) draft distributions; row i is the distribution token i was sampled from.
      - draft_tokens: (k,) long tensor, draft_tokens[i] ~ q[i].
      - p: (k+1, V) target distributions; rows 0..k-1 score the same positions as q,
        row k is the "bonus" position after all k draft tokens.
      - generator: a torch.Generator; use it for EVERY random draw (torch.rand / torch.multinomial
        accept `generator=`).
      Go through i = 0, 1, ...:  accept draft token x_i with probability min(1, p_i(x_i) / q_i(x_i)).
      At the FIRST rejection, sample one token from residual_distribution(p_i, q_i), append it and stop.
      If all k tokens are accepted, append one extra token sampled from p_k.
      Return the emitted tokens as a list of Python ints: the accepted drafts followed by exactly one
      more token, so the length is between 1 and k + 1.

Examples
--------
    p == q             ->  every draft token is accepted, result = draft_tokens + [bonus token]   (length k + 1)
    disjoint supports  ->  the first draft token is rejected, result has length 1
    p = [.5, .5], q = [1, 0]:  expected_acceptance = 0.5 ; residual = [0, 1]

Shapes
------
    p (k+1, V), q (k, V), draft_tokens (k,) -> list of 1..k+1 ints;  k >= 1, q[i, x_i] > 0.

Aim for
-------
O(k V), no loop over the vocabulary. Be able to argue out loud why the output law equals p (see Notes).
"""

from __future__ import annotations

import torch


def residual_distribution(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def expected_acceptance(p: torch.Tensor, q: torch.Tensor) -> float:
    # TODO: your code here
    raise NotImplementedError


def speculative_step(
    p: torch.Tensor, q: torch.Tensor, draft_tokens: torch.Tensor, generator: torch.Generator
) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
