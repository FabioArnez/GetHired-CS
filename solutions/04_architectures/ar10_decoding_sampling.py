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

# >>> HIDE
HINTS = [
    "top-k: torch.topk(logits, k, dim=-1).values[..., -1:] is the k-th largest logit of each row, shaped "
    "(B, 1) so it broadcasts. Every entry strictly below it becomes -inf (masked_fill, not masked_fill_).",
    "top-p: sort each row in descending order and take probs = softmax(sorted logits). A sorted position is "
    "needed iff the probability mass strictly BEFORE it is < p. That mass is an exclusive cumsum: "
    "cumsum(probs) - probs, or a cumsum shifted right by one.",
    "Count the needed positions per row, n (at least 1). The n-th largest logit, sorted[..., n - 1] via gather, "
    "is a threshold: keep logits >= threshold. That handles ties and avoids scattering a mask back through "
    "the sort permutation.",
    "sample_next: argmax if temperature == 0; else logits / temperature -> top_k_filter -> top_p_filter -> "
    "softmax -> torch.multinomial(probs, 1, generator=generator).squeeze(-1). generate: a loop that calls "
    "step_fn and torch.cat's the new column onto the tokens, inside torch.no_grad().",
]
# <<< HIDE


def top_k_filter(logits: torch.Tensor, k: int) -> torch.Tensor:
    # >>> SOLUTION
    if k >= logits.shape[-1]:
        return logits.clone()
    kth = torch.topk(logits, k, dim=-1).values[..., -1:]  # (B, 1): k-th largest per row
    return logits.masked_fill(logits < kth, float("-inf"))  # ties with the k-th value survive
    # <<< SOLUTION


def top_p_filter(logits: torch.Tensor, p: float) -> torch.Tensor:
    # >>> SOLUTION
    if p >= 1.0:
        return logits.clone()
    sorted_logits, _ = torch.sort(logits, dim=-1, descending=True)  # (B, V)
    probs = sorted_logits.softmax(dim=-1)
    cum = probs.cumsum(dim=-1)
    mass_before = torch.cat([torch.zeros_like(cum[..., :1]), cum[..., :-1]], dim=-1)  # exclusive cumsum
    needed = mass_before < p  # a prefix: True until the kept mass reaches p
    n_keep = needed.sum(dim=-1, keepdim=True).clamp(min=1)  # (B, 1); the top token is always kept
    threshold = sorted_logits.gather(-1, n_keep - 1)  # smallest kept logit
    return logits.masked_fill(logits < threshold, float("-inf"))
    # <<< SOLUTION


def sample_next(
    logits: torch.Tensor,
    temperature: float = 1.0,
    top_k: int | None = None,
    top_p: float | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # >>> SOLUTION
    if temperature == 0:
        return logits.argmax(dim=-1)  # greedy
    logits = logits / temperature  # T < 1 sharpens, T > 1 flattens
    if top_k is not None:
        logits = top_k_filter(logits, top_k)
    if top_p is not None:
        logits = top_p_filter(logits, top_p)  # the nucleus is computed on the tempered distribution
    probs = logits.softmax(dim=-1)  # -inf entries get probability exactly 0
    return torch.multinomial(probs, num_samples=1, generator=generator).squeeze(-1)
    # <<< SOLUTION


def generate(
    step_fn: Callable[[torch.Tensor], torch.Tensor],
    prompt: torch.Tensor,
    max_new_tokens: int,
    temperature: float = 1.0,
    top_k: int | None = None,
    top_p: float | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # >>> SOLUTION
    tokens = prompt
    with torch.no_grad():
        for _ in range(max_new_tokens):
            logits = step_fn(tokens)  # (B, V) for the next position
            nxt = sample_next(logits, temperature, top_k, top_p, generator)  # (B,)
            tokens = torch.cat([tokens, nxt[:, None]], dim=1)
    return tokens
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost per decoding step: top-k with torch.topk is O(V log k); top-p needs a full sort, O(V log V).
#   With V ~ 128k this is visible, which is why fast servers sort once and reuse the sorted order
#   for top-k and top-p, or first cut to the top few hundred candidates and then apply top-p.
# * generate() as written re-runs step_fn on the whole prefix every step: O(T^2) model work for T
#   tokens. A KV cache (ar09) stores the keys/values of past tokens so each step only processes the
#   newest token.
# * Temperature: softmax(z / T). T -> 0 gives the argmax (greedy), T = 1 the model's distribution,
#   T -> infinity the uniform distribution. The ORDER of operations matters: temperature before
#   top-p means the nucleus is chosen on the tempered distribution (HF and most servers do this).
# * Why top-p adapts to entropy: top-k keeps a fixed number of tokens. On a peaked distribution
#   (e.g. after "The capital of France is") k = 50 admits 49 junk tokens from the tail; on a flat one
#   (start of a story) k = 50 may cut off plausible options. Top-p keeps a fixed amount of probability
#   MASS, so the nucleus is 1-2 tokens when the model is confident and hundreds when it is not.
#   Min-p (keep tokens with prob >= min_p * max_prob) is a newer, cheaper alternative with the same aim.
# * Pitfalls: filtering probabilities instead of logits and forgetting to renormalise; modifying the
#   logits in place (the caller may reuse them); dividing by temperature 0; forgetting to always keep
#   the top token (p very small would then leave an all -inf row and softmax returns nan);
#   float round-off in the cumsum near p = 1 (hence the p >= 1 shortcut).
# * Follow-ups an interviewer may ask:
#   - Repetition penalties? CTRL-style: for tokens already generated, divide positive logits by
#     theta > 1 and multiply negative ones by theta. OpenAI-style frequency / presence penalties:
#     subtract alpha * count(token) + beta * [count > 0] from the logits.
#   - Beam search vs sampling? Beam search keeps the b best partial sequences by total log-prob. It
#     suits low-entropy tasks with one right answer (translation, ASR, short structured outputs), but
#     for open-ended text the most likely sequence is bland and repetitive ("neural text degeneration",
#     Holtzman et al. 2020); sampling with top-p gives more human-like text. Beam costs b times the
#     compute and memory.
#   - Stopping at EOS in a batch? Keep a `finished` bool mask; after a row emits EOS, overwrite its
#     later samples with a pad id; stop when every row has finished.
#   - Speculative decoding? A small draft model proposes several tokens; the large model scores them
#     in one parallel pass and accepts a prefix with a rejection-sampling rule that keeps the exact
#     target distribution.
# * Related: ar05 (tiny GPT: a real step_fn), ar09 (KV cache), ar18 (BPE tokeniser: where the ids come from).
# <<< HIDE
