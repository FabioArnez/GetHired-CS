"""ar05 · Tiny GPT  (hard · 45 min)

Skills: embeddings, weight tying, initialisation, next-token loss       Similar: nanoGPT, GPT-2
Why it matters: "build a small GPT and train it on a toy sequence" is a common take-home and
live-coding task at LLM labs, and a good test of whether you know the whole pipeline, from
token ids to a loss, including the details people get wrong: tied embeddings, the final
LayerNorm, the initial loss you should expect, and the parameter count.

Problem
-------
A pre-LN causal `Block(d_model, n_heads)` is GIVEN below (it is ar04's answer with the
attention and MLP inlined). For a full mock, delete it and write it again.

Implement `GPT(vocab_size, block_size, d_model, n_layers, n_heads)` with these attributes:

  * `tok_emb = nn.Embedding(vocab_size, d_model)`     token embeddings
  * `pos_emb = nn.Embedding(block_size, d_model)`     learned absolute positions 0..block_size-1
  * `blocks  = nn.ModuleList` of n_layers `Block(d_model, n_heads)`
  * `ln_f    = nn.LayerNorm(d_model)`                  final norm (needed with pre-LN blocks)
  * `lm_head = nn.Linear(d_model, vocab_size, bias=False)`, with its weight TIED to the
    token embedding: `lm_head.weight` must be the same Parameter as `tok_emb.weight`.
  * Initialisation (GPT-2 style): every nn.Linear and nn.Embedding weight ~ N(0, 0.02^2),
    every nn.Linear bias = 0, LayerNorms left at their defaults (weight 1, bias 0).

`forward(idx, targets=None) -> (logits, loss)`:
  * idx: (B, T) int64 token ids, T <= block_size (raise ValueError otherwise).
  * logits: (B, T, vocab_size); logits[:, t] predicts token t + 1.
  * loss: None if targets is None, else the mean cross-entropy over all B * T positions
    between logits and targets (B, T).

Also implement `gpt_param_count(vocab_size, block_size, d_model, n_layers) -> int`: the
closed-form number of parameters of your GPT (a tied weight counts once).

Examples
--------
    model = GPT(vocab_size=64, block_size=16, d_model=32, n_layers=2, n_heads=4)
    logits, loss = model(torch.randint(64, (3, 10)), targets=torch.randint(64, (3, 10)))
    logits.shape -> (3, 10, 64);  loss -> about log(64) = 4.16 at initialisation

Shapes
------
    idx (B, T) -> tok_emb (B, T, D) + pos_emb (T, D) -> blocks -> ln_f -> (B, T, D)
    -> lm_head -> logits (B, T, V);  loss on logits.view(B*T, V) vs targets.view(B*T)

Aim for
-------
Say the expected initial loss before running anything (log V), and derive the parameter
count out loud: V*D + block_size*D + n_layers*(12 D^2 + 13 D) + 2 D.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class Block(nn.Module):
    """GIVEN. Causal pre-LN block: x + Attn(LN(x)), then x + MLP(LN(x)). 12 D^2 + 13 D parameters."""

    def __init__(self, d_model: int, n_heads: int, mlp_ratio: int = 4):
        super().__init__()
        assert d_model % n_heads == 0
        self.n_heads = n_heads
        self.ln1 = nn.LayerNorm(d_model)
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.out_proj = nn.Linear(d_model, d_model)
        self.ln2 = nn.LayerNorm(d_model)
        self.fc1 = nn.Linear(d_model, mlp_ratio * d_model)
        self.fc2 = nn.Linear(mlp_ratio * d_model, d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, D = x.shape
        q, k, v = self.qkv(self.ln1(x)).split(D, dim=-1)
        q, k, v = (t.view(B, T, self.n_heads, -1).transpose(1, 2) for t in (q, k, v))
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)  # (B, H, T, Dh)
        x = x + self.out_proj(a.transpose(1, 2).reshape(B, T, D))
        return x + self.fc2(F.gelu(self.fc1(self.ln2(x))))


class GPT(nn.Module):
    def __init__(self, vocab_size: int, block_size: int, d_model: int, n_layers: int, n_heads: int):
        super().__init__()
        # TODO: store vocab_size / block_size; create tok_emb, pos_emb, blocks, ln_f, lm_head;
        #       tie lm_head.weight to tok_emb.weight; initialise weights N(0, 0.02^2), biases 0.
        raise NotImplementedError

    def forward(
        self, idx: torch.Tensor, targets: torch.Tensor | None = None
    ) -> tuple[torch.Tensor, torch.Tensor | None]:
        # TODO: your code here
        raise NotImplementedError


def gpt_param_count(vocab_size: int, block_size: int, d_model: int, n_layers: int) -> int:
    # TODO: your code here
    raise NotImplementedError
