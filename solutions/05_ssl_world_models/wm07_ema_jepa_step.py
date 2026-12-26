"""wm07 · EMA-JEPA Training Step (V-JEPA Style)  (hard · 40 min)

Skills: masked latent prediction, no_grad targets, gather, optimiser step ordering, EMA     Similar: I-JEPA, V-JEPA 2
Why it matters: this is the training step of the V-JEPA lineage in about 15 lines: a context
encoder sees only the visible tokens, a predictor guesses the representations of the hidden
ones, and an EMA copy of the encoder provides the targets. Getting every detail right
(no_grad, layer-norm on the targets, L1, gather, EMA after the step) is exactly what an
interviewer from a JEPA lab will probe.

Problem
-------
Implement `train_step(batch, encoder, target_encoder, predictor, optimizer, momentum,
context_idx, target_idx) -> float`.

  * batch: (B, N, d_in) tokens (e.g. patch features). context_idx: (B, Nc) and target_idx:
    (B, Nt) LongTensors of token positions (disjoint per sample; see wm06).
  * encoder / target_encoder: `TokenEncoder` (given below), called as enc(tokens, positions)
    with tokens (B, n, d_in), positions (B, n) -> (B, n, dim). target_encoder is an EMA copy
    of encoder; the optimizer holds only the encoder and predictor parameters.
  * predictor: `TokenPredictor` (given), predictor(ctx_emb, ctx_pos, tgt_pos) -> (B, Nt, dim).
  Steps:
    1. Gather the context tokens batch[b, context_idx[b]] -> (B, Nc, d_in); encode them with
       their positions: z = encoder(ctx_tokens, context_idx).
    2. pred = predictor(z, context_idx, target_idx).
    3. Targets, under torch.no_grad(): h = target_encoder(batch, positions 0..N-1 for every
       sample) on the FULL token set; h = F.layer_norm(h, (dim,)) (no affine parameters);
       gather h at target_idx -> (B, Nt, dim).
    4. loss = mean absolute error (L1) between pred and the targets.
    5. optimizer.zero_grad(); loss.backward(); optimizer.step().
    6. THEN the EMA update of the target encoder, under no_grad, with torch._foreach ops:
           target_param <- momentum * target_param + (1 - momentum) * encoder_param
  Return loss.item().

Examples
--------
    momentum = 1.0  -> the target encoder does not change; the online encoder does
    after one call: target == m * target_before + (1 - m) * encoder_AFTER_the_step

Shapes
------
    batch (B, N, d_in) -> ctx tokens (B, Nc, d_in) -> z (B, Nc, dim) -> pred (B, Nt, dim)
    target_encoder(batch) (B, N, dim) -> layer-norm -> gather -> (B, Nt, dim)

Aim for
-------
Say which tensors carry gradients at each line. No loops over the batch.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "Write a tiny gather helper: take(x, idx) = torch.gather(x, 1, idx.unsqueeze(-1).expand(-1, -1, x.shape[-1])).",
    "Online branch: z = encoder(take(batch, context_idx), context_idx); pred = predictor(z, context_idx, target_idx). "
    "Target branch inside torch.no_grad(): positions = torch.arange(N).expand(B, N).",
    "h = F.layer_norm(target_encoder(batch, positions), (h.shape[-1],)); loss = (pred - take(h, target_idx)).abs().mean(). "
    "After optimizer.step(): with torch.no_grad(): torch._foreach_mul_(tp, m); torch._foreach_add_(tp, op, alpha=1 - m).",
]
# <<< HIDE


class TokenEncoder(nn.Module):
    """Given. A one-layer transformer over a subset of tokens with learned positional embeddings."""

    def __init__(self, d_in: int, dim: int, n_positions: int):
        super().__init__()
        self.embed = nn.Linear(d_in, dim)
        self.pos = nn.Parameter(0.1 * torch.randn(n_positions, dim))
        self.block = nn.TransformerEncoderLayer(dim, nhead=2, dim_feedforward=2 * dim, dropout=0.0, batch_first=True)

    def forward(self, tokens: torch.Tensor, positions: torch.Tensor) -> torch.Tensor:
        return self.block(self.embed(tokens) + self.pos[positions])  # (B, n, dim)


class TokenPredictor(nn.Module):
    """Given. Mask tokens at the target positions cross-attend to the context embeddings."""

    def __init__(self, dim: int, n_positions: int):
        super().__init__()
        self.pos = nn.Parameter(0.1 * torch.randn(n_positions, dim))
        self.mask_token = nn.Parameter(torch.zeros(dim))
        self.attn = nn.MultiheadAttention(dim, num_heads=2, batch_first=True)
        self.out = nn.Sequential(nn.LayerNorm(dim), nn.Linear(dim, dim))

    def forward(self, ctx: torch.Tensor, ctx_pos: torch.Tensor, tgt_pos: torch.Tensor) -> torch.Tensor:
        q = self.mask_token + self.pos[tgt_pos]  # (B, Nt, dim): "what is at position p?"
        kv = ctx + self.pos[ctx_pos]
        h, _ = self.attn(q, kv, kv, need_weights=False)
        return self.out(q + h)  # (B, Nt, dim)


def train_step(
    batch: torch.Tensor,
    encoder: nn.Module,
    target_encoder: nn.Module,
    predictor: nn.Module,
    optimizer: torch.optim.Optimizer,
    momentum: float,
    context_idx: torch.Tensor,
    target_idx: torch.Tensor,
) -> float:
    # >>> SOLUTION
    B, N, _ = batch.shape

    def take(x: torch.Tensor, idx: torch.Tensor) -> torch.Tensor:
        return torch.gather(x, 1, idx.unsqueeze(-1).expand(-1, -1, x.shape[-1]))

    # Online branch (carries gradients): encode ONLY the visible tokens, predict the hidden ones.
    z = encoder(take(batch, context_idx), context_idx)  # (B, Nc, dim)
    pred = predictor(z, context_idx, target_idx)  # (B, Nt, dim)

    # Target branch: no graph, full input, layer-norm the features, then pick the target tokens.
    with torch.no_grad():
        positions = torch.arange(N, device=batch.device).expand(B, N)
        h = target_encoder(batch, positions)  # (B, N, dim)
        h = F.layer_norm(h, (h.shape[-1],))
        h = take(h, target_idx)  # (B, Nt, dim)

    loss = (pred - h).abs().mean()  # L1 regression in latent space
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    # EMA AFTER the step: the target tracks the freshly updated online weights.
    with torch.no_grad():
        tp = list(target_encoder.parameters())
        op = list(encoder.parameters())
        torch._foreach_mul_(tp, momentum)
        torch._foreach_add_(tp, op, alpha=1.0 - momentum)
    return loss.item()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Where the anti-collapse comes from: the targets are produced by a network that receives no
#   gradient (no_grad + EMA), so the online branch cannot "move the targets to meet it". A
#   constant representation would still minimise the loss - EMA + stop-gradient only make that
#   solution hard to reach dynamically. Compare LeWM (wm08): targets carry gradients and SIGReg
#   rules the constant solution out explicitly.
# * Why layer-norm the targets: it removes the per-token scale and offset of the target features,
#   so the predictor cannot win by shrinking everything, and it keeps the L1 loss on a fixed
#   scale while the target encoder drifts. (I-JEPA / V-JEPA both normalise the target features.)
# * Why L1: V-JEPA regresses with L1, which is less sensitive than L2 to a few badly predicted
#   tokens; I-JEPA used L2 - know both and say why you would pick one.
# * Compute: the context encoder only processes Nc tokens (cheap: attention is O(Nc^2)), the
#   target encoder processes all N tokens but without storing activations for backward.
# * Common bugs:
#     - target computed on the context tokens only (targets must see the full input);
#     - forgetting no_grad on the target (memory blow-up, and gradients land in target params);
#     - EMA before optimizer.step() (target averages the pre-step weights: off by one step);
#     - putting target params in the optimizer; forgetting zero_grad (gradients accumulate);
#     - gathering with idx of shape (B, Nt) directly (must be expanded to (B, Nt, dim)).
# * DDP: wrap encoder and predictor in DDP; the target encoder stays a plain module updated
#   locally on each rank (weights stay identical because the online weights are). With multiple
#   target blocks (wm06), V-JEPA runs the predictor once per block and averages the losses.
# * Follow-ups: "What is the momentum schedule?" (wm04: a ramp towards 1.0); "What would you
#   monitor for collapse?" (wm09: per-dimension std and RankMe of the target features); "How do
#   you evaluate?" (frozen-backbone attentive probe, V-JEPA style).
# <<< HIDE
