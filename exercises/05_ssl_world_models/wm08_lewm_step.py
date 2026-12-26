"""wm08 · LeWM-Style JEPA Training Step (No EMA, SIGReg)  (hard · 40 min)

Skills: time-major vs batch-major tensors, slicing context/targets, loss composition, gradient paths   Similar: LeWorldModel, LeJEPA
Why it matters: LeWorldModel (LeWM) trains an action-conditioned JEPA world model end to end
with ONE extra loss term and no EMA target, no stop-gradient. Writing its loss from memory -
and answering "what if you detach the target?" and "why SIGReg per time step?" - is the most
direct preparation for a world-model lab coding round.

Problem
-------
Implement `lewm_loss(encoder, predictor, frames, actions, history, n_preds, lam=0.09,
sigreg_fn=sigreg) -> (total, pred_loss, sigreg_term)` (three 0-dim tensors), following the
LeWM reference training step:

  * frames: (B, T, obs_dim) with T = history + n_preds (assert it). actions: (B, T, A); they
    may contain NaN (padding at sequence boundaries): replace NaN by 0.0 WITHOUT modifying the
    caller's tensor.
  * emb = encoder(frames) -> (B, T, D)  (the encoder acts on the last axis).
  * ctx = emb[:, :history], ctx_act = actions[:, :history];
    pred = predictor(ctx, ctx_act) -> (B, history, D): pred[:, t] predicts emb[:, t + n_preds].
  * tgt = emb[:, n_preds:]  (B, history, D). Do NOT detach it: no stop-gradient, no EMA - the
    prediction loss back-propagates into the encoder through BOTH ctx and tgt.
  * pred_loss = mean squared error between pred and tgt (mean over all elements).
  * sigreg_term = sigreg_fn(emb.transpose(0, 1)): SIGReg on the time-major (T, B, D) tensor,
    i.e. one batch of B embeddings per time step.
  * total = pred_loss + lam * sigreg_term.
  A correct `sigreg` (wm03) is given below; the tests also pass their own sigreg_fn.

Examples
--------
    history = 3, n_preds = 1, T = 4:  ctx = emb[:, 0:3], tgt = emb[:, 1:4]
    history = 3, n_preds = 2, T = 5:  ctx = emb[:, 0:3], tgt = emb[:, 2:5]
    lam = 0 -> total == pred_loss

Shapes
------
    frames (B, T, obs) -> emb (B, T, D) -> ctx (B, H, D), tgt (B, H, D), pred (B, H, D)
    emb.transpose(0, 1) (T, B, D) -> SIGReg -> ()

Aim for
-------
Five or six lines of real code. Say out loud which tensors carry gradients.
"""

from __future__ import annotations

import torch
import torch.nn as nn


def sigreg(proj: torch.Tensor, num_proj: int = 256, generator: torch.Generator | None = None) -> torch.Tensor:
    """Given (see wm03). proj (T, B, D) -> sliced Epps-Pulley statistic, averaged over T and directions."""
    if proj.dim() == 2:
        proj = proj.unsqueeze(0)
    B, D = proj.shape[-2], proj.shape[-1]
    A = torch.randn(D, num_proj, generator=generator, device=proj.device, dtype=proj.dtype)
    A = A / A.norm(p=2, dim=0, keepdim=True)
    t = torch.linspace(0.0, 3.0, 17, device=proj.device, dtype=proj.dtype)
    phi = torch.exp(-0.5 * t.square())
    w = torch.full((17,), 2 * 3.0 / 16, device=proj.device, dtype=proj.dtype)
    w[0] = w[-1] = 3.0 / 16
    x_t = (proj @ A).unsqueeze(-1) * t
    err = (x_t.cos().mean(-3) - phi).square() + x_t.sin().mean(-3).square()
    return ((err @ (w * phi)) * B).mean()


def lewm_loss(
    encoder: nn.Module,
    predictor: nn.Module,
    frames: torch.Tensor,
    actions: torch.Tensor,
    history: int,
    n_preds: int,
    lam: float = 0.09,
    sigreg_fn=sigreg,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
