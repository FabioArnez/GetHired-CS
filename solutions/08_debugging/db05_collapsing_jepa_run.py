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

# >>> HIDE
HINTS = [
    "Test SIGReg alone before touching the training step: feed it torch.randn(T, B, D) (should be O(1)) "
    "and a collapsed batch where every b has the same vector at each t (should be large). Which check fails?",
    "Print the norms of the columns of A (A.norm(dim=0)). Are they 1? A projection of N(0, I) onto a "
    "unit vector is N(0, 1); onto a shorter or longer vector it is not, and SIGReg then fights the scale.",
    "Write the shape next to every line of SIGReg.forward. The characteristic function must be an "
    "average over the BATCH axis of a (T, B, M, K) tensor. Which axis is averaged?",
    "In lewm_loss, compare each line with the statement: what happens to a NaN action, and which action "
    "index is paired with emb_t when predicting emb_{t+1}?",
]
# <<< HIDE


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
        # >>> SOLUTION
        A = torch.randn(proj.size(-1), self.num_proj, generator=generator)
        A = A / A.norm(dim=0, keepdim=True)  # unit-norm COLUMNS: each column is a direction
        x_t = (proj @ A).unsqueeze(-1) * self.t  # (T, B, M, K)
        cos_mean = x_t.cos().mean(dim=-3)  # average over the batch axis -> (T, M, K)
        sin_mean = x_t.sin().mean(dim=-3)
        err = (cos_mean - self.phi).square() + sin_mean.square()
        statistic = (err @ self.weights) * proj.size(-2)  # (T, M), scaled by the batch size
        return statistic.mean()
        # === STUB
        # A = torch.randn(proj.size(-1), self.num_proj, generator=generator)
        # A = A / A.norm(dim=-1, keepdim=True)
        # x_t = (proj @ A).unsqueeze(-1) * self.t
        # cos_mean = x_t.cos().mean(dim=0)
        # sin_mean = x_t.sin().mean(dim=0)
        # err = (cos_mean - self.phi).square() + sin_mean.square()
        # statistic = (err @ self.weights) * proj.size(-2)
        # return statistic.mean()
        # <<< SOLUTION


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
    # >>> SOLUTION
    actions = torch.nan_to_num(actions, nan=0.0)  # one NaN anywhere would make every gradient NaN
    emb = encoder(obs)  # (B, T, D)
    pred = predictor(emb[:, :-1], actions[:, :-1])  # (emb_t, a_t) -> emb_{t+1}, t = 0 .. T-2
    pred_loss = (pred - emb[:, 1:]).pow(2).mean()
    sigreg_loss = sigreg(emb.transpose(0, 1), generator=generator)  # SIGReg wants (T, B, D)
    loss = pred_loss + lam * sigreg_loss
    return loss, pred_loss, sigreg_loss
    # === STUB
    # emb = encoder(obs)
    # pred = predictor(emb[:, :-1], actions[:, 1:])
    # pred_loss = (pred - emb[:, 1:]).pow(2).mean()
    # sigreg_loss = sigreg(emb.transpose(0, 1), generator=generator)
    # loss = pred_loss + lam * sigreg_loss
    # return loss, pred_loss, sigreg_loss
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The four bugs
# 1. A / A.norm(dim=-1, keepdim=True) normalises the ROWS of the (D, M) matrix. Each column then has
#    norm about sqrt(D / M) (0.25 for D = 16, M = 256), so a perfect N(0, I) embedding projects to
#    N(0, D/M), not N(0, 1). SIGReg is large on Gaussian data (the "tens instead of O(1)" sanity check)
#    and its minimiser is a Gaussian with the wrong scale (std sqrt(M/D) per dimension).
#    Find it: print A.norm(dim=0). Fix: A.norm(dim=0, keepdim=True).
# 2. mean(dim=0) on the (T, B, M, K) tensor averages over TIME, not over the batch. The test then asks
#    "is each sample's trajectory Gaussian over time?", which says nothing about collapse across the
#    batch: every sample can map to the same trajectory and SIGReg stays small, exactly the logged
#    symptom. With B != T the statistic is also scaled by the wrong N. Find it: annotate shapes, or feed
#    a batch-collapsed input (same vector for every b) and see that SIGReg does not react.
#    Fix: mean(dim=-3) (or mean(dim=1)); the LeJEPA code uses -3 so the same code works for (B, D).
# 3. NaN actions were never replaced. The predictor's input contains NaN, so pred, the loss and every
#    gradient are NaN (NaN * 0 is NaN, so masking the loss afterwards does not help either). Only
#    batches that include a reset step are hit: "some batches give nan from the first step".
#    Find it: assert torch.isfinite(x).all() at every boundary (inputs first). Fix: nan_to_num(nan=0.0)
#    before anything else (or drop those steps).
# 4. predictor(emb[:, :-1], actions[:, 1:]) pairs emb_t with a_{t+1}. Under this dataset's convention
#    a_{t+1} is taken AFTER s_{t+1} is reached, so it carries no information about emb_{t+1}: the
#    predictor learns to ignore actions, and a planner built on it cannot tell good actions from bad.
#    The other convention (actions[:, t] = the action that led INTO state t) exists in real datasets,
#    which is exactly why this bug is common. Find it: write the convention next to the slicing; or
#    test action sensitivity (shuffle actions across the batch, predictions must change).
#    Fix: actions[:, :-1].
#
# Method for collapse
# * Track per-dimension std of the embeddings across the batch, and the effective rank (entropy of
#   the normalised singular values) at every log step; collapse shows there long before the loss does.
# * Unit-test the regulariser on inputs with a known answer: N(0, I) (small), constant (large),
#   N(0, 4 I) (large, wrong scale), N(mu, I) (large, the sin term must catch the shift).
# * Collapse with a flat regulariser means the regulariser is blind, not weak: if SIGReg were merely
#   under-weighted, it would still RISE as the embeddings collapse.
# * Other bugs of this family: lam multiplied into the wrong term; SIGReg fed emb without the
#   transpose (with the batch mean on axis -3 that only changes N, but with mean(dim=1) it averages
#   over time); target emb[:, :-1] instead of emb[:, 1:] (predict the present, see db04).
#
# Follow-ups
# * Why random 1-D projections? By Cramer-Wold, a distribution is Gaussian iff all its 1-D projections
#   are; testing M random directions per step, resampled every step, covers the sphere over training
#   at O(B M K) cost instead of a D-dimensional test.
# * Why the Epps-Pulley (characteristic function) statistic instead of moments? It is bounded, smooth,
#   has stable gradients and is sensitive to all moments; the exp(-u^2/2) window focuses it on the
#   informative low-frequency region.
# * Why multiply by B? Under the null the squared ECF error is O(1/B); scaling by B makes the statistic
#   O(1) whatever the batch size, so lam does not need retuning when B changes.
# * Why no EMA or stop-gradient? SIGReg alone removes the collapse direction, so LeWM trains encoder
#   and predictor end to end; compare with BYOL/I-JEPA (db06), which need an EMA teacher.
# Related: db06 (EMA teacher), db04 (world-model data pipeline), db11 (stop-gradient).
# <<< HIDE
