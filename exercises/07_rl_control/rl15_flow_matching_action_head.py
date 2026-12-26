"""rl15 · A Flow-Matching Action Head  (hard · 40 min)

Skills: conditional flow matching, per-sample time broadcasting, Euler ODE sampling   Similar: pi0, Rectified Flow
Why it matters: generative action heads (Diffusion Policy, pi0's flow-matching "action expert") are how
current robot policies represent MULTIMODAL action chunks. "Explain what a diffusion policy is" appears in
a Mistral research-scientist report (Glassdoor, 2026); the training step and the sampler are the natural
coding follow-up for robotics / VLA roles, and the "why not just regress with MSE?" argument is the point.

Problem
-------
Convention used throughout (rectified flow): t = 0 is pure noise, t = 1 is data. x1 is an expert action
chunk, x0 ~ N(0, I) has the same shape, and every sample in the batch gets ONE time t (a (B,) tensor that
broadcasts over the chunk dimensions).

1. `linear_path(x0, x1, t) -> (x_t, u)`, with x0, x1 of shape (B, ...) (any trailing dims) and t (B,):
       x_t = (1 - t) * x0 + t * x1        the point at time t on the straight line from x0 to x1
       u   = x1 - x0                      its velocity d x_t / dt (the regression target)
2. `flow_matching_loss(model, obs, actions, generator=None) -> scalar tensor`, actions (B, H, A):
     * draw, IN THIS ORDER (the tests replay the generator):
           x0 = torch.randn(actions.shape, generator=generator, dtype=actions.dtype)
           t  = torch.rand(B, generator=generator, dtype=actions.dtype)
     * x_t, u = linear_path(x0, actions, t)
     * return the mean over ALL elements of (model(x_t, t, obs) - u) ** 2.
3. `sample_actions(model, obs, n_steps=10, generator=None) -> (B, H, A)`: integrate dx/dt = v(x, t, obs)
   from t = 0 to t = 1 with n_steps explicit Euler steps of size dt = 1 / n_steps:
       x = torch.randn(B, model.horizon, model.act_dim, generator=generator, dtype=obs.dtype)
       for k = 0, ..., n_steps - 1:   x = x + dt * model(x, t_k, obs),   t_k = k * dt as a (B,) tensor
   Euler evaluates the field at the START of each step. No gradients are needed here.

A velocity model is any callable `model(x_t, t, obs) -> (B, H, A)` with x_t (B, H, A), t (B,), obs (B, O)
and integer attributes `model.horizon` (H) and `model.act_dim` (A). Given:
  * `VelocityMLP(act_dim, horizon, obs_dim, hidden=64)`: an MLP on [flattened x_t, t, obs].
  * `make_obstacle_data(n, horizon=2, seed=0) -> (obs (n, 1), actions (n, H, 1))`: obs = 1 means "obstacle
    ahead": the expert swerves left (-1) or right (+1) with probability 1/2 each and keeps that choice for
    the whole chunk; obs = 0 means "clear": the expert goes straight (0).
  * `train_flow_policy(obs, actions, steps=300, lr=3e-3, seed=0) -> VelocityMLP`: full-batch Adam on YOUR
    flow_matching_loss. The tests use it and check that your samples cover BOTH swerves, while an MSE
    regressor trained on the same data outputs "straight ahead" (the mean) into the obstacle.

Examples
--------
    linear_path(x0=[[[0.]], [[2.]]], x1=[[[1.]], [[-2.]]], t=[0.25, 0.5])
        -> x_t = [[[0.25]], [[0.]]],   u = [[[1.]], [[-4.]]]
    field v = c (constant):       sample_actions -> x0 + c, exactly, for every n_steps
    field v = 2 t, n_steps = 4:   sample_actions -> x0 + 2 * (0 + 1/4 + 2/4 + 3/4) / 4 = x0 + 0.75
                                  (the exact ODE solution is x0 + 1: Euler's error, O(1 / n_steps))

Shapes
------
    obs (B, O)   actions, x0, x_t, u, model output, samples (B, H, A)   t (B,)   loss ()

Aim for
-------
No Python loop over the batch (only over the n_steps integration steps). Be ready to explain why an MSE
regressor goes straight into the obstacle and why the flow does not.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class VelocityMLP(nn.Module):
    """v_theta(x_t, t, obs): a small MLP on the concatenation [x_t flattened, t, obs] -> (B, H, A)."""

    def __init__(self, act_dim: int, horizon: int, obs_dim: int, hidden: int = 64):
        super().__init__()
        self.act_dim, self.horizon = act_dim, horizon
        self.net = nn.Sequential(
            nn.Linear(horizon * act_dim + 1 + obs_dim, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, horizon * act_dim),
        )

    def forward(self, x_t: torch.Tensor, t: torch.Tensor, obs: torch.Tensor) -> torch.Tensor:
        B = x_t.shape[0]
        h = torch.cat([x_t.reshape(B, -1), t.reshape(B, 1).to(x_t.dtype), obs.to(x_t.dtype)], dim=-1)
        return self.net(h).view(B, self.horizon, self.act_dim)


def make_obstacle_data(n: int, horizon: int = 2, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    """Half the samples see an obstacle (obs = 1, swerve -1 or +1 for the whole chunk), half do not (obs = 0,
    action 0). A little Gaussian noise (std 0.05) is added to the actions."""
    g = torch.Generator().manual_seed(seed)
    obstacle = torch.arange(n) % 2 == 0
    side = torch.where(torch.rand(n, generator=g) < 0.5, -1.0, 1.0)
    mode = torch.where(obstacle, side, torch.zeros(n))
    actions = mode[:, None, None].expand(n, horizon, 1) + 0.05 * torch.randn(n, horizon, 1, generator=g)
    return obstacle.float()[:, None], actions


def linear_path(x0: torch.Tensor, x1: torch.Tensor, t: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def flow_matching_loss(
    model, obs: torch.Tensor, actions: torch.Tensor, generator: torch.Generator | None = None
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sample_actions(
    model, obs: torch.Tensor, n_steps: int = 10, generator: torch.Generator | None = None
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def train_flow_policy(
    obs: torch.Tensor, actions: torch.Tensor, steps: int = 300, lr: float = 3e-3, seed: int = 0
) -> VelocityMLP:
    """Given: full-batch Adam on flow_matching_loss (seeded model init and seeded noise/time draws)."""
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed + 1)
    model = VelocityMLP(actions.shape[2], actions.shape[1], obs.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    for _ in range(steps):
        loss = flow_matching_loss(model, obs, actions, generator=g)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model
