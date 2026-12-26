"""db05 · The Collapsing JEPA Run (4 bugs)  (hard · 35 min)

Skills: JEPA world models, SIGReg (Epps-Pulley on random projections), axes     Similar: LeJEPA, LeWorldModel
Why it matters: world-model labs train encoder + predictor end to end in latent space, and the failure
they fear is representation collapse. Debugging a collapsing run means checking the anti-collapse
regulariser against its definition, axis by axis, and checking the data that reaches the loss.

The situation
-------------
A LeWorldModel-style training step. An encoder maps observations (B, T, obs_dim) to embeddings
emb (B, T, D); a predictor maps (emb_t, a_t) to a prediction of emb_{t+1}; SIGReg pushes the
distribution of the embeddings towards an isotropic Gaussian N(0, I) so that the trivial solution
(every observation -> the same embedding) is penalised.

`SIGReg(knots=17, num_proj=256)`, called as `sigreg(proj, generator=None)` with proj (T, B, D):
  1. Draw A = torch.randn(D, num_proj, generator=generator) and normalise each COLUMN to unit
     norm: every column is a random direction on the sphere. Resampled at every call.
  2. Project: x = proj @ A, shape (T, B, M). For each time step t and direction m, compare the
     empirical characteristic function over the BATCH, ecf(u) = mean_b exp(i u x[t, b, m]), with the
     N(0, 1) one, exp(-u^2 / 2), at the knots u = linspace(0, 3, knots):
         err(u) = (mean_b cos(u x) - exp(-u^2/2))^2 + (mean_b sin(u x))^2
  3. Integrate with trapezoid weights 2 du (du = 3 / (knots - 1)), halved at the two endpoints,
     times the window exp(-u^2 / 2) (these are the given `self.weights`). statistic[t, m] =
     B * sum_u err(u) weight(u). Return the mean over t and m (a scalar).

`lewm_loss(encoder, predictor, sigreg, obs, actions, lam, generator=None)` returns
(loss, pred_loss, sigreg_loss):
  * Dataset convention: actions[:, t] is the action taken in state t; it leads to state t + 1.
    Missing actions are stored as NaN (e.g. at the step where an episode was reset); they must be
    treated as zero actions.
  * emb = encoder(obs), (B, T, D). For t = 0 .. T-2 the predictor maps (emb_t, a_t) to a prediction of
    emb_{t+1}; pred_loss is the mean squared error over all those predictions (no stop-gradient:
    LeWM trains encoder and predictor end to end).
  * sigreg_loss = sigreg(emb.transpose(0, 1), generator); loss = pred_loss + lam * sigreg_loss.

With lam = 0.1 the run collapses: within a hundred steps the per-dimension std of the embeddings
across the batch drops from about 0.3 to a few hundredths and the prediction loss goes to ~0
(predicting a constant is easy), while the logged SIGReg term sits flat around 25 from the first step
to the last, as if it could not see the collapse. Sanity check: SIGReg on i.i.d. N(0, I) vectors
(T=8, B=64, D=16) returns about 20 instead of about 1. Some batches give a nan loss from the very first
step. And in runs that avoid the collapse (lam = 1) the predictor ignores its action input: shuffling
the actions across the batch does not change its predictions. There are exactly 4 bugs, two in
`SIGReg.forward` and two in `lewm_loss`.

What the tests check
--------------------
  * SIGReg against a reference implementation written in the test (same random directions).
  * SIGReg is O(1) on Gaussian embeddings and large on embeddings collapsed across the batch.
  * lewm_loss against a reference; NaN actions act as zeros; which action conditions which prediction.
  * A 40-step training run on toy data does not collapse.

Shapes
------
    obs (B, T, obs_dim), actions (B, T, action_dim), emb (B, T, D), sigreg input (T, B, D)
    x = proj @ A: (T, B, M);  x[..., None] * knots: (T, B, M, K);  batch mean -> (T, M, K)
"""

from __future__ import annotations

import torch
import torch.nn as nn


class SIGReg(nn.Module):
    def __init__(self, knots: int = 17, num_proj: int = 256):
        super().__init__()
        self.num_proj = num_proj
        t = torch.linspace(0, 3, knots)
        dt = 3 / (knots - 1)
        trapezoid = torch.full((knots,), 2 * dt)
        trapezoid[[0, -1]] = dt
        window = torch.exp(-t.square() / 2)
        self.register_buffer("t", t)
        self.register_buffer("phi", window)  # the N(0, 1) characteristic function at the knots
        self.register_buffer("weights", trapezoid * window)

    def forward(self, proj: torch.Tensor, generator: torch.Generator | None = None) -> torch.Tensor:
        A = torch.randn(proj.size(-1), self.num_proj, generator=generator)
        A = A / A.norm(dim=-1, keepdim=True)
        x_t = (proj @ A).unsqueeze(-1) * self.t
        cos_mean = x_t.cos().mean(dim=0)
        sin_mean = x_t.sin().mean(dim=0)
        err = (cos_mean - self.phi).square() + sin_mean.square()
        statistic = (err @ self.weights) * proj.size(-2)
        return statistic.mean()


class Encoder(nn.Module):
    def __init__(self, obs_dim: int, emb_dim: int, hidden: int = 32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(obs_dim, hidden), nn.GELU(), nn.Linear(hidden, emb_dim))

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        return self.net(obs)


class Predictor(nn.Module):
    def __init__(self, emb_dim: int, action_dim: int, hidden: int = 32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(emb_dim + action_dim, hidden), nn.GELU(), nn.Linear(hidden, emb_dim))

    def forward(self, emb: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
        return self.net(torch.cat([emb, actions], dim=-1))


def lewm_loss(
    encoder: nn.Module,
    predictor: nn.Module,
    sigreg: SIGReg,
    obs: torch.Tensor,
    actions: torch.Tensor,
    lam: float,
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    emb = encoder(obs)
    pred = predictor(emb[:, :-1], actions[:, 1:])
    pred_loss = (pred - emb[:, 1:]).pow(2).mean()
    sigreg_loss = sigreg(emb.transpose(0, 1), generator=generator)
    loss = pred_loss + lam * sigreg_loss
    return loss, pred_loss, sigreg_loss
