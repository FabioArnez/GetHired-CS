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
      normalise(max(0, p - q)) for two distributions p, q of shape (V,).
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

# >>> HIDE
HINTS = [
    "Draw ONE uniform u = torch.rand((), generator=generator) per position and accept iff u < p[i, x] / q[i, x]. "
    "(u < min(1, r) is the same as u < r, because u < 1 always.)",
    "Rejection: residual = (p_i - q_i).clamp(min=0), divide by its sum, then torch.multinomial(residual, 1, generator=generator). "
    "Do NOT sample from p_i: that would double-count the mass p already got through the accept branch.",
    "Loop i over range(k): on accept append x_i and continue; on reject append the residual sample and return. "
    "If the loop ends, append torch.multinomial(p[k], 1, generator=generator).",
]
# <<< HIDE


def residual_distribution(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    r = (p - q).clamp(min=0)
    total = r.sum()
    if total <= 0:  # p == q: nothing to correct (this branch is never reached in practice)
        return p.clone()
    return r / total
    # <<< SOLUTION


def expected_acceptance(p: torch.Tensor, q: torch.Tensor) -> float:
    # >>> SOLUTION
    return torch.minimum(p, q).sum().item()  # = 1 - TV(p, q)
    # <<< SOLUTION


def speculative_step(
    p: torch.Tensor, q: torch.Tensor, draft_tokens: torch.Tensor, generator: torch.Generator
) -> list[int]:
    # >>> SOLUTION
    out: list[int] = []
    for i in range(q.shape[0]):
        x = int(draft_tokens[i])
        u = torch.rand((), generator=generator)
        if u < p[i, x] / q[i, x]:  # accept with prob min(1, p/q)
            out.append(x)
        else:  # first rejection: resample from the residual and stop
            out.append(int(torch.multinomial(residual_distribution(p[i], q[i]), 1, generator=generator)))
            return out
    # every draft token accepted: the target pass gave us a free extra token
    out.append(int(torch.multinomial(p[q.shape[0]], 1, generator=generator)))
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why the output law is exactly p (one position; the multi-token case follows by induction):
#   1. Emit x with probability q(x) * min(1, p(x)/q(x)) = min(p(x), q(x)) via "draft then accept".
#   2. The rejection probability is 1 - sum_x min(p, q) = sum_x max(0, p - q) (both sides are 1 - alpha).
#   3. On rejection we emit x with probability max(0, p(x) - q(x)) / sum max(0, p - q): the alpha-cancelling term.
#   4. Total: min(p, q) + max(0, p - q) = p(x). Everywhere q > p we accept less than the draft proposes and the
#      residual is zero; everywhere p > q the shortfall is exactly filled by the residual.
#
# Speed-up: with per-token acceptance alpha (assumed the same everywhere) one target pass emits
#   E[tokens] = (1 - alpha^(k+1)) / (1 - alpha)      (= 1 + alpha + ... + alpha^k)
# tokens. If a draft pass costs c times a target pass, wall-clock speed-up ~ E[tokens] / (1 + c k). Larger k helps
# only while alpha^k stays high: at alpha = 0.8, k = 4 gives 3.4 tokens per pass, k = 8 only 4.3.
# alpha = 1 - TV(p, q) is why draft/target must be well aligned: distillation of the draft helps directly.
# Temperature matters too: greedy/low-temperature decoding has peaked p and q, so alpha is high.
#
# Common bugs: sampling the correction from p (not the residual); forgetting the bonus token on full accept;
# continuing to verify positions after the first rejection (later rows are conditioned on a rejected prefix);
# using q(x)/p(x); drawing tokens from a global RNG rather than the generator (breaks reproducibility).
#
# Follow-ups an interviewer asks:
#   * Draft models: a small model of the same family (e.g. 1B for 70B), or n-gram / prompt-lookup drafts.
#     Only the alpha matters for correctness; a bad draft costs speed, never quality.
#   * Medusa-style heads / EAGLE: extra heads on the target's own hidden states propose several tokens (often a
#     tree of candidates verified in one pass), so no separate draft model needs to be hosted or kept in sync.
#   * Why does one target pass verify k tokens? The causal transformer computes all positions in parallel
#     during prefill, and decoding is memory-bandwidth-bound, so k+1 positions cost about one.
#   * Related: ar09 (KV cache: after rejection, roll the cache back to the accepted prefix), ar10 (sampling).
# <<< HIDE
