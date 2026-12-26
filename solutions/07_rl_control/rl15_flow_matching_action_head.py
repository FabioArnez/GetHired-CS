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

# >>> HIDE
HINTS = [
    "linear_path: t is (B,) but x0 is (B, H, A). Reshape t so it broadcasts over every trailing dim: "
    "t.view(-1, *[1] * (x0.dim() - 1)) gives (B, 1, 1). Do NOT draw a separate t per element.",
    "The loss is plain regression of the model's velocity onto u = x1 - x0 at a random point of a random "
    "straight line: x0 = randn, t = rand(B) (in that order), x_t, u = linear_path(x0, actions, t), "
    "then F.mse_loss(model(x_t, t, obs), u). The model gets the (B,) t, not the broadcast one.",
    "Sampler: x = randn(B, model.horizon, model.act_dim); dt = 1 / n_steps; for k in range(n_steps): "
    "t = torch.full((B,), k * dt); x = x + dt * model(x, t, obs). Wrap it in torch.no_grad().",
]
# <<< HIDE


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
    # >>> SOLUTION
    tb = t.view(-1, *[1] * (x0.dim() - 1))  # (B,) -> (B, 1, ..., 1): one time per sample
    x_t = (1 - tb) * x0 + tb * x1
    u = x1 - x0  # constant along the line: rectified-flow paths are straight
    return x_t, u
    # <<< SOLUTION


def flow_matching_loss(
    model, obs: torch.Tensor, actions: torch.Tensor, generator: torch.Generator | None = None
) -> torch.Tensor:
    # >>> SOLUTION
    B = actions.shape[0]
    x0 = torch.randn(actions.shape, generator=generator, dtype=actions.dtype)  # noise end of the path
    t = torch.rand(B, generator=generator, dtype=actions.dtype)  # one time per chunk
    x_t, u = linear_path(x0, actions, t)
    # Conditional FM: regress onto the per-pair velocity. Its minimizer is the MARGINAL field
    # v*(x, t, obs) = E[x1 - x0 | x_t = x, obs], which transports N(0, I) to p(actions | obs).
    return F.mse_loss(model(x_t, t, obs), u)
    # <<< SOLUTION


def sample_actions(
    model, obs: torch.Tensor, n_steps: int = 10, generator: torch.Generator | None = None
) -> torch.Tensor:
    # >>> SOLUTION
    B = obs.shape[0]
    x = torch.randn(B, model.horizon, model.act_dim, generator=generator, dtype=obs.dtype)
    dt = 1.0 / n_steps
    with torch.no_grad():  # inference: no graph over n_steps network calls
        for k in range(n_steps):
            t = torch.full((B,), k * dt, dtype=obs.dtype)  # left end of the step
            x = x + dt * model(x, t, obs)
    return x
    # <<< SOLUTION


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


# >>> HIDE
# Notes
# -----
# * The one-paragraph answer to "what is a diffusion / flow policy?": learn p(action chunk | observation)
#   with a generative model instead of regressing one action. Training corrupts expert chunks with noise and
#   teaches a network, conditioned on the observation, to undo the corruption (predict the noise in DDPM,
#   the velocity here). Acting starts from Gaussian noise and integrates / denoises for K steps into a
#   chunk. Why: demonstrations are multimodal (left or right around the obstacle, several grasps) and MSE
#   regression returns E[a | o], the average of the modes, which can be an invalid action (straight into
#   the obstacle). A generative head samples ONE mode per chunk, and chunking (rl12) keeps it committed.
# * Why the conditional loss works (Lipman et al., 2023; Liu et al., 2022): we regress onto u = x1 - x0 of
#   a single random (noise, data) pair, but the MSE minimizer is the conditional mean
#   v*(x, t, o) = E[x1 - x0 | x_t = x, o], the marginal velocity field whose ODE maps N(0, I) at t = 0 to
#   the data distribution at t = 1 (same marginals as the random straight lines). The gradients of the
#   conditional and marginal losses are equal, so the conditional one is all you need. Consequence: the
#   loss does NOT go to 0 (u is random given x_t); do not read its value as sample quality.
# * Flow matching vs DDPM Diffusion Policy (Chi et al., 2023; ar15):
#     - DDPM: discrete noise schedule (e.g. 100 training steps), epsilon-prediction, stochastic ancestral
#       sampling; Diffusion Policy trains with 100 DDPM steps and samples with ~10 DDIM steps on the real
#       robot, predicting 16 actions and executing 8 before replanning.
#     - FM: continuous t, a straight (linear) path, velocity prediction, deterministic ODE sampling. With a
#       Gaussian x0 it is a diffusion model under a particular schedule and parameterization: from x_t and
#       v you get x1_hat = x_t + (1 - t) v and eps_hat = x_t - t v. Its appeal is simplicity (no schedule
#       tables, no posterior variances) and fairly straight trajectories, so few Euler steps suffice.
#     - For a single target point a (a Dirac), v*(x, t) = (a - x) / (1 - t) and ONE Euler step from t = 0
#       lands exactly on a. Curvature (and so the need for more steps) comes from the multimodality.
# * Steps vs latency at control frequency: each Euler step is one forward pass of the action head. At
#   50 Hz a new action is due every 20 ms. Without chunking, encoder + n_steps passes must fit in 20 ms;
#   with chunks inferred while the previous segment executes, they must fit in (executed segment length)
#   x 20 ms, and the robot must not pause between segments. Latency grows linearly in n_steps. pi0
#   (Black et al., 2024) uses a 3B VLM plus a ~300M action expert, H = 50 action chunks and 10 Euler steps;
#   the VLM prefix (images + language) is encoded once and its KV cache is reused by all 10 steps, so only
#   the small expert is rerun. Fewer steps: rectified-flow "reflow", consistency / shortcut models or
#   distillation to 1-2 steps. Inference delay: run the next chunk while executing the current one and
#   blend or inpaint the overlap (temporal ensembling in rl12, "real-time chunking" for flow policies).
# * Conventions differ, so state yours: pi0's paper writes noise at tau = 0 and actions at tau = 1 (as
#   here) but samples tau from a shifted Beta distribution that puts more weight on the noisy end; its
#   open-source code flips time (t = 1 is noise, integrate from 1 down to 0 with dt = -1/n).
# * Conditioning in real models: sinusoidal time embeddings, then FiLM / AdaLN-Zero (ar16) or
#   cross-attention from action tokens to observation tokens (pi0: action tokens attend to the VLM prefix
#   with a block-causal mask). Concatenation, as in VelocityMLP, is the minimal version.
# * Pitfalls: t of shape (B,) multiplied into (B, H, A) without reshaping (broadcasts against the LAST dim
#   or errors); drawing one t per element instead of per chunk; flipping the target sign (x0 - x1) or the
#   interpolation (t * x0 + (1 - t) * x1) without flipping the sampler; evaluating the field at the end of
#   each step (t = (k + 1) / n); starting the sampler from zeros instead of noise (no diversity); building
#   an autograd graph over all n_steps calls at inference.
# * Follow-ups an interviewer may ask:
#     - "How many steps would you use on the robot, and how would you choose?" Sweep 1-20 steps on task
#       success and latency; 5-10 is typical for FM, and the task success curve saturates early.
#     - "Could you get uncertainty out of it?" Sample N chunks for the same observation: their spread is a
#       (mostly aleatoric) signal, and disagreement across modes is the multimodality itself; the ODE also
#       gives exact log-likelihoods via the instantaneous change of variables (trace of dv/dx), usable as
#       an OoD score (with the usual caveats of likelihood-based OoD detection).
#     - "Why not a Gaussian mixture or discretized tokens?" GMMs need the number of modes and are hard to
#       train in high dimensions; tokenized actions (RT-2, OpenVLA, FAST) handle multimodality through the
#       categorical distribution but pay in autoregressive decoding latency and quantization.
#     - "What about classifier-free guidance?" Drop the condition some of the time during training and mix
#       conditional / unconditional velocities at sampling, as in ar15.
# * Related: rl12 (action chunking, temporal ensembling), ar15 (DDPM), ar16 (AdaLN-Zero conditioning),
#   rl07 (a unimodal Gaussian policy: what this head replaces).
# <<< HIDE
