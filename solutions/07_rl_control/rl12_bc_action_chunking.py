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

# >>> HIDE
HINTS = [
    "Give every step an episode id: ep = torch.cumsum(dones.long(), 0) - dones.long() (the done step "
    "still belongs to its own episode). Then idx = t[:, None] + k[None, :] is (T, H).",
    "Valid entries: idx < T and ep[idx] == ep[t]. Clamp idx to T - 1 before indexing, gather "
    "actions[idx_clamped] (T, H, A), and zero the padding with mask[..., None].",
    "temporal_ensemble: for each t, the contributors are s = lo..t with lo = max(0, t - H + 1); their "
    "proposals are chunks[s, t - s]; weights torch.exp(-k * torch.arange(t - lo + 1)), normalised. "
    "A loop over t is fine here (execution is online anyway).",
]
# <<< HIDE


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
    # >>> SOLUTION
    T = actions.shape[0]
    d = dones.long()
    ep = torch.cumsum(d, 0) - d  # episode id; the done step still belongs to its episode
    idx = torch.arange(T)[:, None] + torch.arange(horizon)[None, :]  # (T, H): absolute time of each slot
    idx_c = idx.clamp(max=T - 1)
    mask = (idx < T) & (ep[idx_c] == ep[:, None])  # inside the data AND inside the same episode
    chunks = actions[idx_c] * mask[..., None].to(actions.dtype)  # zero the padding
    return chunks, mask
    # <<< SOLUTION


def masked_l1_loss(pred: torch.Tensor, target: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    m = mask[..., None].to(pred.dtype)
    total = ((pred - target).abs() * m).sum()
    count = m.sum() * pred.shape[-1]
    return total / count.clamp(min=1.0)  # all-padding batch -> 0, not NaN
    # <<< SOLUTION


def temporal_ensemble(chunks: torch.Tensor, k: float = 0.01) -> torch.Tensor:
    # >>> SOLUTION
    T, H, A = chunks.shape
    out = torch.empty(T, A, dtype=chunks.dtype)
    for t in range(T):
        lo = max(0, t - H + 1)  # oldest chunk that still covers time t
        s = torch.arange(lo, t + 1)
        proposals = chunks[s, t - s]  # (n, A), ordered oldest -> newest
        w = torch.exp(-k * torch.arange(len(s), dtype=chunks.dtype))  # i = 0 is the oldest
        out[t] = (w[:, None] * proposals).sum(0) / w.sum()
    return out
    # <<< SOLUTION


def fit_chunk_policy(
    obs: torch.Tensor,
    actions: torch.Tensor,
    dones: torch.Tensor,
    horizon: int,
    steps: int = 300,
    lr: float = 1e-2,
    seed: int = 0,
) -> ChunkPolicy:
    # >>> SOLUTION
    torch.manual_seed(seed)
    chunks, mask = make_action_chunks(actions, dones, horizon)
    policy = ChunkPolicy(obs.shape[1], actions.shape[1], horizon)
    opt = torch.optim.Adam(policy.parameters(), lr=lr)
    for _ in range(steps):
        loss = masked_l1_loss(policy(obs), chunks, mask)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return policy
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: chunk construction O(T * H * A) time and memory (it materialises the windows;
#   large datasets build them lazily in the Dataset's __getitem__). Ensembling O(T * H * A).
# * Why chunking helps with compounding errors: a single-step BC policy makes a small error at every
#   step, drifts off the expert's state distribution, and errors compound (O(T^2 eps) regret in the
#   horizon for naive BC, Ross & Bagnell). Predicting H actions at once cuts the number of decisions by
#   H and makes each prediction a coherent open-loop plan; temporal ensembling then smooths the
#   switch between overlapping plans while keeping some closed-loop reactivity.
# * Why it helps with multimodality and pauses: human demos contain idle periods and multiple ways
#   to do a task; a chunk commits to one mode for H steps instead of averaging modes step by step
#   (which gives dithering). The L1 loss (median-seeking) is also less mode-averaging than L2. ACT
#   additionally uses a CVAE latent to capture the modes.
# * The padding mask matters: without it the model is trained to output zeros ("stop") near every
#   episode end. ACT itself pads and masks with `is_pad`; Diffusion Policy pads by repeating the
#   boundary action instead. Say which one you use.
# * Diffusion Policy in one paragraph: model p(action chunk | observation) with a denoising diffusion
#   model (a 1-D temporal U-Net or a transformer conditioned on observation features). Training: add
#   Gaussian noise to expert chunks and regress the noise; inference: start from noise and denoise in
#   K steps (DDIM for speed). It represents multimodal action distributions well and executes chunks
#   with receding-horizon control (predict 16, execute 8).
# * VLA models in one paragraph: vision-language-action models start from a pretrained VLM and output
#   robot actions. OpenVLA (7B, Llama-2 + SigLIP/DINOv2) discretises each action dimension into 256
#   bins and predicts them as tokens autoregressively; OpenVLA-OFT switches to parallel decoding of
#   continuous action chunks with an L1 loss. pi0 (Physical Intelligence) attaches a flow-matching
#   "action expert" to a PaliGemma VLM and generates 50-step action chunks at up to 50 Hz, trained on
#   large cross-embodiment data then fine-tuned per task. All of them rely on chunking.
# * Pitfalls: windows crossing episode boundaries (use episode ids, not t + k < T only); averaging the
#   loss over padded entries (ACT's code does .mean() over everything, which down-weights short chunks);
#   reversing the ensembling order; forgetting to reset the ensembling buffer between episodes.
# * Online ensembling: keep a buffer all_actions[t_query, t_target, A]; at step t write the new chunk
#   into row t, columns t..t+H-1, then average column t over the rows that are filled.
# <<< HIDE
