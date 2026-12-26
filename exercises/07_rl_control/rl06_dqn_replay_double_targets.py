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


class ReplayBuffer:
    def __init__(self, capacity: int, obs_dim: int):
        # TODO: preallocate self.obs, self.actions, self.rewards, self.next_obs, self.dones
        #       (shapes and dtypes in the problem statement) and the ring-buffer bookkeeping.
        raise NotImplementedError

    def add(self, obs, action: int, reward: float, next_obs, done: bool) -> None:
        # TODO: your code here
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def sample(self, batch_size: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
        # TODO: your code here
        raise NotImplementedError


def td_targets(
    rewards: torch.Tensor,
    dones: torch.Tensor,
    next_q_online: torch.Tensor,
    next_q_target: torch.Tensor,
    gamma: float,
    double: bool = True,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def huber_loss(pred: torch.Tensor, target: torch.Tensor, delta: float = 1.0) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def dqn_loss(q_values: torch.Tensor, actions: torch.Tensor, targets: torch.Tensor, delta: float = 1.0) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
