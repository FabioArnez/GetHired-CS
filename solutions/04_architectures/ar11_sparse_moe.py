"""ar11 · Sparse Mixture-of-Experts with Top-2 Routing  (hard · 40 min)

Skills: top-k routing, gather/index_add, per-expert token batching       Similar: Mixtral, Switch Transformer
Why it matters: most frontier LLMs are sparse MoEs. Interviewers at LLM labs ask you to write the
routing layer and then probe the systems side: why experts only see their own tokens, what the
load-balancing loss is for, and how experts are spread over GPUs.

Problem
-------
The expert network is given: `Expert(d_model, d_hidden)` is a SwiGLU MLP (as in Mixtral / LLaMA),
    Expert(x) = w2( silu(w1 x) * w3 x ),   w1, w3: d_model -> d_hidden,  w2: d_hidden -> d_model.

Implement `SparseMoE(d_model, d_hidden, n_experts, top_k=2)`:

  * Attributes (the tests use these names): `self.router = nn.Linear(d_model, n_experts, bias=False)`,
    `self.experts = nn.ModuleList` of n_experts `Expert(d_model, d_hidden)`, `self.n_experts`,
    `self.top_k`. Require 1 <= top_k <= n_experts.
  * `forward(x) -> (y, router_logits)` with x: (B, T, d_model). For every token independently:
      1. router logits = router(token), shape (n_experts,);
      2. pick the top_k experts with the largest logits;
      3. mixing weights = softmax over the top_k SELECTED logits only (they sum to 1);
      4. y(token) = sum over the selected experts e of weight_e * experts[e](token).
    Return y: (B, T, d_model) and router_logits: (B, T, n_experts) (needed for the auxiliary loss).
  * Sparsity requirement: call each expert ONCE per forward pass, on a (n_e, d_model) batch holding
    exactly the n_e tokens routed to it (skip experts with no tokens). Running every expert on every
    token and masking afterwards is numerically fine but defeats the purpose; the tests count the
    rows each expert processes.

Also implement the Switch-Transformer load-balancing loss
`load_balancing_loss(router_logits, top_k) -> scalar tensor` for logits of shape (..., n_experts):

    aux = n_experts * sum_i f_i * P_i
    f_i = (number of top_k assignments that go to expert i) / (N * top_k)   (N = number of tokens;
          every token makes top_k assignments, so sum_i f_i = 1)
    P_i = mean over tokens of softmax(router_logits)_i   (softmax over ALL experts)

f_i is a count (no gradient); the gradient flows through P_i. The loss equals 1 when routing is
perfectly balanced and grows to n_experts / top_k when every token picks the same top_k experts
with near-certainty.

Examples
--------
    moe = SparseMoE(d_model=16, d_hidden=32, n_experts=4, top_k=2)
    y, logits = moe(torch.randn(2, 5, 16))        # y: (2, 5, 16), logits: (2, 5, 4)

    token logits [3.0, 1.0, 2.0, 0.0] -> experts 0 and 2, weights softmax([3, 2]) = [0.731, 0.269]

    load_balancing_loss(logits for 4 tokens whose rows are the 4 rotations of [3, 2, 1, 0], top_k=2) -> 1.0
    load_balancing_loss(8 tokens all with logits [10, 9, -10, -10], top_k=2)                      -> ~2.0

Shapes
------
    x (B, T, D) -> tokens (N, D), N = B*T -> router logits (N, E) -> top-k indices, weights (N, k)
    expert e: (n_e, D) -> (n_e, D), scattered back (index_add) into y (N, D) -> (B, T, D)

Aim for
-------
A Python loop over EXPERTS is fine (that is what real implementations do); no loop over tokens.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "Flatten the tokens: flat = x.reshape(-1, D), so everything below is (N, ...). "
    "logits = self.router(flat); vals, idx = logits.topk(self.top_k, dim=-1); weights = vals.softmax(-1).",
    "For expert e, torch.where(idx == e) returns two index tensors: which tokens chose e, and in which "
    "of their k slots. Those give both the rows to feed the expert and the matching mixing weights.",
    "Accumulate: out = torch.zeros_like(flat); out.index_add_(0, token_ids, expert(flat[token_ids]) * "
    "weights[token_ids, slot, None]). A token that picked two experts receives two contributions.",
    "Aux loss: probs = logits.softmax(-1) over all experts; P = probs.mean(0); counts = "
    "F.one_hot(topk_idx, E).sum((0, 1)); f = counts / counts.sum(); return E * (f * P).sum().",
]
# <<< HIDE


class Expert(nn.Module):
    """SwiGLU feed-forward network: w2(silu(w1 x) * w3 x). Given, not part of the exercise."""

    def __init__(self, d_model: int, d_hidden: int):
        super().__init__()
        self.w1 = nn.Linear(d_model, d_hidden, bias=False)  # gate projection
        self.w3 = nn.Linear(d_model, d_hidden, bias=False)  # up projection
        self.w2 = nn.Linear(d_hidden, d_model, bias=False)  # down projection

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.w2(F.silu(self.w1(x)) * self.w3(x))


class SparseMoE(nn.Module):
    def __init__(self, d_model: int, d_hidden: int, n_experts: int, top_k: int = 2):
        super().__init__()
        # >>> SOLUTION
        if not 1 <= top_k <= n_experts:
            raise ValueError("need 1 <= top_k <= n_experts")
        self.n_experts, self.top_k = n_experts, top_k
        self.router = nn.Linear(d_model, n_experts, bias=False)
        self.experts = nn.ModuleList(Expert(d_model, d_hidden) for _ in range(n_experts))
        # === STUB
        # # TODO: check 1 <= top_k <= n_experts; store self.n_experts and self.top_k; create
        # #   self.router  = nn.Linear(d_model, n_experts, bias=False)
        # #   self.experts = nn.ModuleList of n_experts Expert(d_model, d_hidden)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        B, T, D = x.shape
        flat = x.reshape(-1, D)  # (N, D)
        router_logits = self.router(flat)  # (N, E)
        top_vals, top_idx = router_logits.topk(self.top_k, dim=-1)  # (N, k), (N, k)
        weights = top_vals.softmax(dim=-1)  # (N, k): renormalised over the chosen experts only

        out = torch.zeros_like(flat)
        for e, expert in enumerate(self.experts):
            token_ids, slot = torch.where(top_idx == e)  # tokens that chose e, and in which slot
            if token_ids.numel() == 0:
                continue  # no tokens routed here: no compute at all
            contrib = expert(flat[token_ids]) * weights[token_ids, slot, None]  # (n_e, D)
            out.index_add_(0, token_ids, contrib)  # scatter-add back to the token positions
        return out.reshape(B, T, D), router_logits.reshape(B, T, self.n_experts)
        # <<< SOLUTION


def load_balancing_loss(router_logits: torch.Tensor, top_k: int) -> torch.Tensor:
    # >>> SOLUTION
    E = router_logits.shape[-1]
    logits = router_logits.reshape(-1, E)  # (N, E)
    probs = logits.softmax(dim=-1)  # over ALL experts
    top_idx = logits.topk(top_k, dim=-1).indices  # (N, k)
    counts = F.one_hot(top_idx, E).sum(dim=(0, 1)).to(probs.dtype)  # (E,) assignments per expert
    f = counts / counts.sum()  # fraction of the N * k assignments; no gradient (it is a count)
    P = probs.mean(dim=0)  # (E,) mean router probability; carries the gradient
    return E * (f * P).sum()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Compute: each token runs k experts instead of E, so FLOPs per token ~ k * (3 * D * H * 2) plus the
#   router's D * E. Parameters grow with E, compute with k. Mixtral 8x7B: 8 experts, top-2, ~47B total
#   parameters but ~13B "active" per token.
# * top-k then softmax over the selected logits (Mixtral) is the same as softmax over all experts
#   followed by renormalising the k selected probabilities. Switch Transformer (k = 1) instead
#   multiplies the expert output by the un-renormalised probability, otherwise the router would get
#   no gradient (softmax over a single logit is always 1).
# * The router only gets gradient through the mixing weights of the experts it chose; top-k itself is
#   not differentiable. That is why an unbalanced router can collapse: popular experts get trained
#   more, get better, get chosen more. The aux loss counters this: f_i is a non-differentiable count,
#   so the gradient of f_i * P_i lowers the probability of the experts that are currently overloaded.
#   Typical weight: 1e-2 times the aux loss added to the LM loss.
# * Pitfalls: softmax over all E logits for the mixing weights (weights do not sum to 1 over the chosen
#   experts); forgetting that a token appears in TWO experts' batches (index_add, not assignment);
#   using `out[token_ids] += ...` (fine here because token_ids are unique per expert, but it breaks
#   silently when indices repeat, unlike index_add_); running dense experts and masking.
# * Follow-ups an interviewer may ask:
#   - Capacity factor and token dropping? With static shapes (TPUs, fixed-size all-to-all buffers)
#     each expert processes at most C = capacity_factor * N * k / E tokens; overflow tokens are dropped
#     (they skip the MoE and ride the residual connection). Capacity factor 1.0-1.25 in training.
#     Dropless MoE (MegaBlocks) uses block-sparse matmuls / grouped GEMMs to avoid dropping.
#   - Expert parallelism? Experts are sharded across devices. Each device routes its local tokens,
#     an all-to-all sends each token to the device that hosts its expert, experts run, and a second
#     all-to-all brings the outputs back: two all-to-alls per MoE layer. Load imbalance shows up as
#     stragglers and overflowing buffers, which is another reason to balance.
#   - Router z-loss (ST-MoE)? Penalise mean(logsumexp(router_logits)^2) to keep router logits small;
#     improves stability, especially in low precision.
#   - DeepSeek-MoE / V3? Many small fine-grained experts plus always-on shared experts, and an
#     aux-loss-free balancing scheme that adds a per-expert bias to the routing scores only for the
#     top-k selection, adjusted online from the observed load.
# * Related: ar07 (SwiGLU, the expert FFN), ds02 (collectives, including all-to-all).
# <<< HIDE
