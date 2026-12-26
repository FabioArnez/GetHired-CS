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

# >>> HIDE
HINTS = [
    "Hint 1: forward is four steps: x = tok_emb(idx) + pos_emb(torch.arange(T, device=idx.device)); "
    "x = block(x) for each block; x = ln_f(x); logits = lm_head(x).",
    "Hint 2: tie the weights with one assignment in __init__: self.lm_head.weight = self.tok_emb.weight. "
    "model.parameters() then yields that Parameter once.",
    "Hint 3: initialise with a loop over self.modules(): if isinstance(module, (nn.Linear, nn.Embedding)) "
    "call nn.init.normal_(module.weight, 0.0, 0.02); for an nn.Linear with a bias, nn.init.zeros_(module.bias).",
    "Hint 4: loss = F.cross_entropy(logits.reshape(-1, V), targets.reshape(-1)). Parameters: each block has "
    "12 D^2 + 13 D; add V*D (shared embedding/head), block_size*D and 2*D for ln_f.",
]
# <<< HIDE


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
        # >>> SOLUTION
        self.vocab_size, self.block_size = vocab_size, block_size
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(block_size, d_model)
        self.blocks = nn.ModuleList(Block(d_model, n_heads) for _ in range(n_layers))
        self.ln_f = nn.LayerNorm(d_model)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)
        self.lm_head.weight = self.tok_emb.weight  # weight tying: one (V, D) Parameter, two uses
        for module in self.modules():  # GPT-2 init (the tied weight is visited twice: harmless)
            if isinstance(module, (nn.Linear, nn.Embedding)):
                nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)
        # === STUB
        # # TODO: store vocab_size / block_size; create tok_emb, pos_emb, blocks, ln_f, lm_head;
        # #       tie lm_head.weight to tok_emb.weight; initialise weights N(0, 0.02^2), biases 0.
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(
        self, idx: torch.Tensor, targets: torch.Tensor | None = None
    ) -> tuple[torch.Tensor, torch.Tensor | None]:
        # >>> SOLUTION
        B, T = idx.shape
        if T > self.block_size:
            raise ValueError(f"sequence length {T} exceeds block_size {self.block_size}")
        pos = torch.arange(T, device=idx.device)  # (T,)
        x = self.tok_emb(idx) + self.pos_emb(pos)  # (B, T, D) + (T, D) broadcasts
        for block in self.blocks:
            x = block(x)
        x = self.ln_f(x)
        logits = self.lm_head(x)  # (B, T, V)
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.reshape(B * T, -1), targets.reshape(B * T))
        return logits, loss
        # <<< SOLUTION


def gpt_param_count(vocab_size: int, block_size: int, d_model: int, n_layers: int) -> int:
    # >>> SOLUTION
    d = d_model
    per_block = 12 * d * d + 13 * d  # qkv 3d^2+3d, out d^2+d, fc1 4d^2+4d, fc2 4d^2+d, 2 LNs 4d
    embeddings = vocab_size * d + block_size * d  # the LM head reuses tok_emb: no extra V*d
    return embeddings + n_layers * per_block + 2 * d  # + final LayerNorm
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Initial loss: with small init the logits are nearly equal, the softmax is nearly uniform,
#   and the cross-entropy is log(V) (4.16 for V = 64, 10.8 for GPT-2's 50257). If your first
#   loss is much larger, the logits are too big (e.g. default N(0, 1) nn.Embedding init
#   through a tied head gives logit std ~ sqrt(D)); if it is much smaller, you are probably
#   leaking the target (a non-causal mask, or a shifted-by-zero target). This is the single
#   most useful sanity check when a training run starts.
# * Why tie? The input embedding and the output layer both map between tokens and the same
#   D-dim space; tying (Press & Wolf, 2017) saves V*D parameters (38.6M for GPT-2 small, 31% of
#   its 124M) and usually helps small models. Many large models (Llama 2/3 7B+, Mistral 7B)
#   do not tie; small ones (GPT-2, Gemma) often do. Pitfall: assign the Parameter, do not copy
#   the data (copying makes two independent tensors that drift apart during training).
# * Parameter count: V*D + T_max*D + L*(12 D^2 + 13 D) + 2 D. For GPT-2 small (V=50257, T=1024,
#   D=768, L=12) that is 124.4M. Rule of thumb: non-embedding params ~ 12 L D^2.
# * FLOPs: forward ~ 2 * N_params per token (plus attention's 4 * L * T * D); training
#   (forward + backward) ~ 6 * N per token. Tokens seen x 6N is the standard compute estimate.
# * GPT-2 also scales the init of each residual projection (out_proj, fc2) by 1/sqrt(2 L),
#   because each block adds two contributions to the residual stream and their variance
#   accumulates with depth.
# * Positional embeddings: learned absolute positions cannot extrapolate past block_size;
#   modern LLMs use RoPE (ar06). Without any positional signal, a causal model can still
#   infer position (the causal mask breaks permutation symmetry), but much less reliably.
# * Common bugs: forgetting ln_f; pos_emb(arange(T)) on the wrong device; loss on logits
#   shifted twice (here the dataset already gives targets = idx shifted by one); calling
#   .view on a non-contiguous tensor; F.cross_entropy on (B, T, V) without reshaping (it
#   expects the class dim second).
# * Follow-ups: "How do you generate?" (loop: crop to block_size, take logits[:, -1], sample,
#   append; see ar10 and the KV cache in ar09). "Mixed precision?" (bf16 autocast, keep the
#   loss/softmax in fp32). "Why can all T positions be trained in one forward pass?"
#   (teacher forcing: the causal mask guarantees logits[:, t] only saw tokens <= t, so each
#   position is an independent next-token example; generation, in contrast, is sequential).
# * Related: ar04 (block), ar06 (RoPE), ar09 (KV cache), ar10 (decoding).
# <<< HIDE
