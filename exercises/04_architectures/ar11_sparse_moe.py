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
        # TODO: check 1 <= top_k <= n_experts; store self.n_experts and self.top_k; create
        #   self.router  = nn.Linear(d_model, n_experts, bias=False)
        #   self.experts = nn.ModuleList of n_experts Expert(d_model, d_hidden)
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError


def load_balancing_loss(router_logits: torch.Tensor, top_k: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
