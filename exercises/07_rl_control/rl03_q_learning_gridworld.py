"""rl03 · Tabular Q-Learning on a Gridworld  (medium · 30 min)

Skills: TD control, epsilon-greedy, terminal vs time-limit bootstrapping     Similar: Sutton & Barto ex. 6.6 (cliff)
Why it matters: Q-learning is the smallest complete RL agent, and DQN (rl06) is this update with a
neural network, a replay buffer and a target network. Writing it from scratch shows you know what
"off-policy" means, where the max goes, and why terminal transitions must not bootstrap.

Problem
-------
`CliffWorld(n_rows, n_cols)` (given below) is a grid with the start in the bottom-left corner, the
goal in the bottom-right corner and a cliff on the bottom row between them. States are integers
s = row * n_cols + col; actions are 0 = up, 1 = right, 2 = down, 3 = left. Each move costs -1;
moving into the cliff costs -100 and ends the episode; reaching the goal ends the episode. Moves
into the outer wall leave you where you are. `reset() -> s`, `step(a) -> (s_next, reward, done)`.

Implement:

1. `epsilon_greedy(q_row, epsilon, rng) -> int`: with probability epsilon a uniformly random action,
   otherwise a greedy action, breaking ties UNIFORMLY AT RANDOM among the maximizers.
   `rng` is a `np.random.Generator`; use it for every random draw.
2. `q_update(Q, s, a, r, s_next, done, alpha, gamma) -> float`: one in-place Q-learning update
       target = r                                  if done
              = r + gamma * max_a' Q[s_next, a']   otherwise
       Q[s, a] += alpha * (target - Q[s, a])
   Return the TD error (target - Q[s, a]) computed BEFORE the update.
3. `q_learning(env, n_episodes, alpha, gamma, epsilon, rng, max_steps=200) -> Q`: start from a
   zero table of shape (env.n_states, env.n_actions); for each episode reset the env, act
   epsilon-greedily, update after every step, and stop the episode on `done` or after `max_steps`
   steps (a time limit: that last transition is NOT terminal, so it still bootstraps).

Examples
--------
    epsilon_greedy(np.array([0., 5., 5., 1.]), 0.0, rng)  ->  1 or 2 (each about half the time)
    Q = np.zeros((2, 2)); q_update(Q, 0, 1, r=-1.0, s_next=1, done=True, alpha=0.5, gamma=0.9)
        -> returns -1.0 and sets Q[0, 1] = -0.5

    On CliffWorld(4, 6) after training, the greedy path from the start is
    up, right x 5, down: 7 moves along the cliff edge (the optimal return is -7).

Aim for
-------
O(1) work per environment step (apart from the argmax over A actions). Seeded and reproducible.
"""

from __future__ import annotations

import numpy as np


class CliffWorld:
    """Grid with a cliff on the bottom row between the start (bottom-left) and the goal (bottom-right)."""

    MOVES = ((-1, 0), (0, 1), (1, 0), (0, -1))  # up, right, down, left

    def __init__(self, n_rows: int = 4, n_cols: int = 6):
        self.n_rows, self.n_cols = n_rows, n_cols
        self.n_states, self.n_actions = n_rows * n_cols, 4
        self.start = (n_rows - 1) * n_cols
        self.goal = n_rows * n_cols - 1
        self.cliff = set(range(self.start + 1, self.goal))
        self.state = self.start

    def reset(self) -> int:
        self.state = self.start
        return self.state

    def step(self, action: int) -> tuple[int, float, bool]:
        r, c = divmod(self.state, self.n_cols)
        dr, dc = self.MOVES[action]
        r = min(max(r + dr, 0), self.n_rows - 1)
        c = min(max(c + dc, 0), self.n_cols - 1)
        self.state = r * self.n_cols + c
        if self.state in self.cliff:
            return self.state, -100.0, True
        return self.state, -1.0, self.state == self.goal


def greedy_path(env: CliffWorld, Q: np.ndarray, max_steps: int = 100) -> list[int]:
    """States visited when following argmax Q from the start (used by the tests)."""
    s = env.reset()
    path = [s]
    for _ in range(max_steps):
        s, _, done = env.step(int(np.argmax(Q[s])))
        path.append(s)
        if done:
            break
    return path


def epsilon_greedy(q_row: np.ndarray, epsilon: float, rng: np.random.Generator) -> int:
    # TODO: your code here
    raise NotImplementedError


def q_update(
    Q: np.ndarray, s: int, a: int, r: float, s_next: int, done: bool, alpha: float, gamma: float
) -> float:
    # TODO: your code here
    raise NotImplementedError


def q_learning(
    env: CliffWorld,
    n_episodes: int,
    alpha: float,
    gamma: float,
    epsilon: float,
    rng: np.random.Generator,
    max_steps: int = 200,
) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
