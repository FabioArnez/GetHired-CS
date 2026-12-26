"""rl06 · DQN Pieces: Replay Buffer and Double-DQN Targets  (medium · 30 min)

Skills: ring buffer on preallocated arrays, gather/argmax, stop-gradient targets     Similar: DQN, Double DQN
Why it matters: the parts of DQN that people get wrong in live coding are not the network but the
plumbing: an O(1) circular buffer, a target that bootstraps through the right network and stops at
terminal states, and gathering Q(s, a) for the actions actually taken. The same pieces reappear in
SAC, TD3 and offline RL.

Problem
-------
1. `ReplayBuffer(capacity, obs_dim)`: a circular buffer with preallocated NumPy arrays
       obs (capacity, obs_dim) float32,  actions (capacity,) int64,  rewards (capacity,) float32,
       next_obs (capacity, obs_dim) float32,  dones (capacity,) float32
   - `add(obs, action, reward, next_obs, done)` writes one transition; once full, it overwrites the
     OLDEST transition. O(1), no list appends, no reallocation.
   - `__len__()` = number of stored transitions (at most capacity).
   - `sample(batch_size, rng) -> dict` with keys "obs", "actions", "rewards", "next_obs", "dones":
     batch_size transitions drawn uniformly WITH replacement from the stored ones, using the
     `np.random.Generator` rng. Rows must stay aligned (row i of every array is one transition).

2. `td_targets(rewards, dones, next_q_online, next_q_target, gamma, double=True) -> (B,)`
       double=False:  y = r + gamma * (1 - done) * max_a Q_target(s', a)
       double=True:   a* = argmax_a Q_online(s', a),   y = r + gamma * (1 - done) * Q_target(s', a*)
   Torch tensors: rewards, dones (B,), next_q_* (B, A). The result carries no gradient.

3. `huber_loss(pred, target, delta=1.0) -> scalar`: mean over elements of
       0.5 * e^2                    if |e| <= delta
       delta * (|e| - 0.5 * delta)  otherwise,        e = pred - target

4. `dqn_loss(q_values, actions, targets, delta=1.0) -> scalar`: the Huber loss between Q(s, a) of
   the actions taken (q_values is (B, A), actions (B,) int64) and the targets (treated as constants).

Examples
--------
    next_q_online = [[1, 5]], next_q_target = [[3, 2]], r = [0], done = [0], gamma = 1
        double=False -> [3.0]  (max of the target net)
        double=True  -> [2.0]  (the online net picks action 1, the target net evaluates it)
    huber_loss(torch.tensor([0.5, 3.0]), torch.zeros(2))  ->  mean(0.125, 2.5) = 1.3125

Shapes
------
    buffer arrays: see above      q_values, next_q_*: (B, A)      everything else: (B,)

Aim for
-------
O(1) add, O(batch) sample. No Python loop over the batch anywhere.
"""

from __future__ import annotations

import numpy as np
import torch

# >>> HIDE
HINTS = [
    "Ring buffer: keep a write index `ptr` and a `size`. add writes at ptr, then ptr = (ptr + 1) % "
    "capacity and size = min(size + 1, capacity). sample: idx = rng.integers(0, size, size=batch_size), "
    "then index every array with the same idx.",
    "Double DQN: a_star = next_q_online.argmax(dim=1, keepdim=True); q_next = next_q_target.gather(1, "
    "a_star).squeeze(1). Plain DQN: q_next = next_q_target.max(dim=1).values. Wrap it in torch.no_grad().",
    "Terminal transitions: multiply the bootstrap term by (1 - dones). dqn_loss: q_taken = "
    "q_values.gather(1, actions[:, None]).squeeze(1), then huber_loss(q_taken, targets.detach()).",
]
# <<< HIDE


class ReplayBuffer:
    def __init__(self, capacity: int, obs_dim: int):
        # >>> SOLUTION
        self.capacity = capacity
        self.obs = np.zeros((capacity, obs_dim), dtype=np.float32)
        self.actions = np.zeros(capacity, dtype=np.int64)
        self.rewards = np.zeros(capacity, dtype=np.float32)
        self.next_obs = np.zeros((capacity, obs_dim), dtype=np.float32)
        self.dones = np.zeros(capacity, dtype=np.float32)
        self.ptr = 0  # next slot to write
        self.size = 0  # number of valid transitions
        # === STUB
        # # TODO: preallocate self.obs, self.actions, self.rewards, self.next_obs, self.dones
        # #       (shapes and dtypes in the problem statement) and the ring-buffer bookkeeping.
        # raise NotImplementedError
        # <<< SOLUTION

    def add(self, obs, action: int, reward: float, next_obs, done: bool) -> None:
        # >>> SOLUTION
        i = self.ptr
        self.obs[i] = obs
        self.actions[i] = action
        self.rewards[i] = reward
        self.next_obs[i] = next_obs
        self.dones[i] = float(done)
        self.ptr = (self.ptr + 1) % self.capacity  # wrap around: overwrite the oldest next time
        self.size = min(self.size + 1, self.capacity)
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        return self.size
        # <<< SOLUTION

    def sample(self, batch_size: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
        # >>> SOLUTION
        idx = rng.integers(0, self.size, size=batch_size)  # only the filled part, with replacement
        return {
            "obs": self.obs[idx],
            "actions": self.actions[idx],
            "rewards": self.rewards[idx],
            "next_obs": self.next_obs[idx],
            "dones": self.dones[idx],
        }
        # <<< SOLUTION


def td_targets(
    rewards: torch.Tensor,
    dones: torch.Tensor,
    next_q_online: torch.Tensor,
    next_q_target: torch.Tensor,
    gamma: float,
    double: bool = True,
) -> torch.Tensor:
    # >>> SOLUTION
    with torch.no_grad():  # targets are constants: no gradient into either network
        if double:
            a_star = next_q_online.argmax(dim=1, keepdim=True)  # select with the online net
            q_next = next_q_target.gather(1, a_star).squeeze(1)  # evaluate with the target net
        else:
            q_next = next_q_target.max(dim=1).values
        return rewards + gamma * (1.0 - dones.float()) * q_next
    # <<< SOLUTION


def huber_loss(pred: torch.Tensor, target: torch.Tensor, delta: float = 1.0) -> torch.Tensor:
    # >>> SOLUTION
    err = pred - target
    abs_err = err.abs()
    quad = 0.5 * err**2
    lin = delta * (abs_err - 0.5 * delta)
    return torch.where(abs_err <= delta, quad, lin).mean()
    # <<< SOLUTION


def dqn_loss(q_values: torch.Tensor, actions: torch.Tensor, targets: torch.Tensor, delta: float = 1.0) -> torch.Tensor:
    # >>> SOLUTION
    q_taken = q_values.gather(1, actions.long().unsqueeze(1)).squeeze(1)  # Q(s, a) for the taken a
    return huber_loss(q_taken, targets.detach(), delta)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: add O(obs_dim), sample O(batch * obs_dim), memory O(capacity * obs_dim). Storing
#   next_obs doubles memory; large-scale buffers store only obs and index t + 1 (careful at episode
#   boundaries and at the write pointer), and images as uint8.
# * Why a replay buffer: consecutive transitions are strongly correlated; uniform sampling from a
#   large buffer decorrelates minibatches and reuses data (off-policy learning makes this legal).
#   Prioritised replay samples by |TD error| and corrects with importance weights.
# * Target network: a copy of the online network used for the bootstrap target, synced every C
#   steps (hard update: target.load_state_dict(online.state_dict()), e.g. C = 10k env steps) or
#   softly every step: theta_target <- tau * theta + (1 - tau) * theta_target with tau ~ 0.005 (the
#   Polyak update used by DDPG/TD3/SAC). Without it the target moves with every gradient step and the
#   regression chases itself (the "deadly triad": function approximation + bootstrapping + off-policy).
# * Why Double DQN: max_a Q(s', a) over noisy estimates is biased upward (E[max] >= max E). Decoupling
#   selection (online net) from evaluation (target net) removes most of that overestimation at zero
#   extra cost, because the target net is already there.
# * Why Huber: the gradient of the squared error grows with the TD error; Huber's gradient is capped at
#   delta, which keeps rare huge errors (early training, reward outliers) from blowing up updates.
#   torch.nn.functional.huber_loss(pred, target, delta=delta) is the library version; smooth_l1_loss
#   equals huber / beta.
# * Pitfalls: sampling from the unfilled zeros (use size, not capacity); forgetting (1 - done);
#   q_values[:, actions] (gives a (B, B) matrix!) instead of gather; letting gradient flow into the
#   target; bool dones in arithmetic; treating time-limit truncation as terminal (rl01 Notes).
# * Follow-ups: n-step returns, dueling heads (V + A - mean A), distributional RL (C51, QR-DQN),
#   continuous actions -> DDPG/TD3/SAC (rl07) because the max over a becomes an optimisation.
# <<< HIDE
