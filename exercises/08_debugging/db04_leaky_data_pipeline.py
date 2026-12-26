"""db04 · A Leaky Data Pipeline (3 bugs)  (medium · 25 min)

Skills: train/test hygiene, alignment of paired arrays, window indexing     Similar: any world-model data loader
Why it matters: most "the model is great offline and useless online" stories are data bugs, not model
bugs. World-model and robotics labs build exactly this kind of pipeline (episodes -> windows ->
normalized tensors), and a debugging round will expect you to audit it line by line.

The situation
-------------
The dataset is a set of E recorded episodes: observations `obs` (E, T, F) and actions `actions`
(E, T, A), where action a_t is applied in state s_t and leads to s_{t+1}. The pipeline should:

  * `split_episodes(obs, actions, test_frac, seed)`: shuffle the EPISODES (seeded; the pairing between
    obs[e] and actions[e] must be preserved) and put n_test = round(test_frac * E) of them in the test
    split. Returns (obs_train, act_train, obs_test, act_test).
  * `make_windows(obs, actions, context)`: for every episode e and start s in 0 .. T - context - 1,
    the input is obs[e, s:s+K] and actions[e, s:s+K] (K = context), and the target is the NEXT
    observation obs[e, s+K]. Returns (ctx_obs (N, K, F), ctx_act (N, K, A), target (N, F)) with
    N = E * (T - K), ordered episode by episode, then by s.
  * `build_datasets(obs, actions, context, test_frac=0.25, seed=0)`: split, then standardize the
    observations with a per-feature mean and std computed on the TRAINING episodes only (over episodes
    and time; std is the population std plus 1e-8), apply the same transform to the test episodes, and
    window both splits. Actions are not normalized. Returns a dict with keys "train" and "test"
    (each the tuple from make_windows) and "mean", "std" (each (F,)).

The next-step model trained on this data reaches an almost-zero training loss within one epoch
(suspiciously fast) and the test loss looks just as good. Yet in closed loop the model is useless: its
predictions ignore the actions it is given. And when a colleague corrected a calibration error in a few
TEST episodes, the TRAINING tensors changed, although no training episode was touched. There are
exactly 3 bugs, one per function.

What the tests check
--------------------
  * make_windows on arange data: exact inputs and targets.
  * split_episodes: every (obs, actions) pair comes from the same original episode; the splits are
    disjoint, cover everything, have the right sizes, and are reproducible for a fixed seed.
  * build_datasets: mean/std come from the training episodes; changing the test episodes does not
    change the training data at all; the test data use the training statistics.

Aim for
-------
Write down, for each function, one property you could assert on synthetic data where you know the answer.
"""

from __future__ import annotations

import numpy as np


def split_episodes(
    obs: np.ndarray, actions: np.ndarray, test_frac: float, seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    obs, actions = obs.copy(), actions.copy()
    rng.shuffle(obs)
    rng.shuffle(actions)
    n_test = int(round(test_frac * len(obs)))
    return obs[n_test:], actions[n_test:], obs[:n_test], actions[:n_test]


def make_windows(
    obs: np.ndarray, actions: np.ndarray, context: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    E, T, _ = obs.shape
    xs, us, ys = [], [], []
    for e in range(E):
        for s in range(T - context):
            xs.append(obs[e, s : s + context])
            us.append(actions[e, s : s + context])
            ys.append(obs[e, s + context - 1])
    return np.stack(xs), np.stack(us), np.stack(ys)


def build_datasets(
    obs: np.ndarray, actions: np.ndarray, context: int, test_frac: float = 0.25, seed: int = 0
) -> dict:
    mean = obs.mean(axis=(0, 1))
    std = obs.std(axis=(0, 1)) + 1e-8
    obs = (obs - mean) / std
    obs_tr, act_tr, obs_te, act_te = split_episodes(obs, actions, test_frac, seed)
    return {
        "train": make_windows(obs_tr, act_tr, context),
        "test": make_windows(obs_te, act_te, context),
        "mean": mean,
        "std": std,
    }
