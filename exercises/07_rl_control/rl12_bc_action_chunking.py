"""rl12 · Behaviour Cloning with Action Chunking  (medium · 30 min)

Skills: windowing with padding masks, masked losses, temporal ensembling     Similar: ACT (ALOHA), Diffusion Policy
Why it matters: modern robot-learning policies (ACT, Diffusion Policy, pi0, OpenVLA-OFT) predict a
CHUNK of future actions from each observation. The data pipeline (windows that must not cross
episode boundaries), the masked loss and the execution-time ensembling are where the bugs live, and
they are natural live-coding material for manipulation / VLA roles.

Problem
-------
Demonstrations are stored flat and time-major, with the rl01 convention: `dones[t] = True` means
step t is the LAST step of its episode (the end of the data also ends an episode).

1. `make_action_chunks(actions, dones, horizon) -> (chunks, mask)`
   actions (T, A) float tensor, dones (T,) bool tensor, horizon H >= 1.
       chunks[t, k] = actions[t + k]   if step t + k exists and is in the same episode as t
                    = 0                otherwise (padding)
       mask[t, k]   = True for real entries, False for padding.       chunks (T, H, A), mask (T, H)
2. `masked_l1_loss(pred, target, mask) -> scalar`: the mean of |pred - target| over the valid
   entries only, i.e. sum(mask[..., None] * |pred - target|) / (mask.sum() * A); return 0 (not
   NaN) if nothing is valid.
3. `temporal_ensemble(chunks, k=0.01) -> (T, A)`: at execution, a chunk is predicted at EVERY step;
   chunk s (predicted at time s) proposes chunks[s, j] for time s + j. The executed action at time t
   averages every proposal for t, from the chunks s = max(0, t - H + 1), ..., t, with weights
       w_i = exp(-k * i),   i = 0 for the OLDEST contributing chunk, 1 for the next, ...
   normalised to sum to 1 (ACT's convention: k > 0 favours older predictions, k = 0 is a plain mean).
4. `fit_chunk_policy(obs, actions, dones, horizon, steps=300, lr=1e-2, seed=0) -> ChunkPolicy`:
   torch.manual_seed(seed); build chunks and mask; create `ChunkPolicy(obs_dim, act_dim, horizon)`
   (given); train it full-batch with Adam(lr) on masked_l1_loss(policy(obs), chunks, mask).

Examples
--------
    actions = [[0], [1], [2], [3], [4]], dones = [F, F, T, F, T], horizon = 3
    chunks[:, :, 0] = [[0, 1, 2], [1, 2, 0], [2, 0, 0], [3, 4, 0], [4, 0, 0]]
    mask            = [[T, T, T], [T, T, F], [T, F, F], [T, T, F], [T, F, F]]

    temporal_ensemble with H = 2, A = 1, k = 0: chunks = [[[1], [2]], [[3], [4]]]
        t = 0: only chunk 0 proposes (1)            -> 1
        t = 1: chunk 0 proposes 2, chunk 1 proposes 3 -> 2.5

Shapes
------
    obs (T, O)   actions (T, A)   dones (T,)   chunks, pred (T, H, A)   mask (T, H)   ensemble (T, A)

Aim for
-------
make_action_chunks without a Python loop over t (index arithmetic + an episode id per step).
"""

from __future__ import annotations

import torch
import torch.nn as nn


class ChunkPolicy(nn.Module):
    """MLP mapping an observation (O,) to a chunk of H future actions (H, A)."""

    def __init__(self, obs_dim: int, act_dim: int, horizon: int, hidden: int = 64):
        super().__init__()
        self.horizon, self.act_dim = horizon, act_dim
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, horizon * act_dim),
        )

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        return self.net(obs).view(-1, self.horizon, self.act_dim)


def make_expert_data(n_episodes: int = 20, ep_len: int = 12, gain: float = 0.3, seed: int = 0):
    """Expert for a 2-D point s' = s + a: a = -gain * s. Returns (obs (T, 2), actions (T, 2), dones (T,))."""
    g = torch.Generator().manual_seed(seed)
    obs, acts, dones = [], [], []
    for _ in range(n_episodes):
        s = torch.rand(2, generator=g) * 2 - 1
        for t in range(ep_len):
            a = -gain * s
            obs.append(s)
            acts.append(a)
            dones.append(t == ep_len - 1)
            s = s + a
    return torch.stack(obs), torch.stack(acts), torch.tensor(dones)


def make_action_chunks(
    actions: torch.Tensor, dones: torch.Tensor, horizon: int
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def masked_l1_loss(pred: torch.Tensor, target: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def temporal_ensemble(chunks: torch.Tensor, k: float = 0.01) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def fit_chunk_policy(
    obs: torch.Tensor,
    actions: torch.Tensor,
    dones: torch.Tensor,
    horizon: int,
    steps: int = 300,
    lr: float = 1e-2,
    seed: int = 0,
) -> ChunkPolicy:
    # TODO: your code here
    raise NotImplementedError
