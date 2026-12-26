"""db04 · A Leaky Data Pipeline (3 bugs)  (medium · 25 min)

Skills: train/test hygiene, alignment of paired arrays, window indexing     Similar: any world-model data loader
Why it matters: most "the model is great offline and useless online" stories are data bugs, not model
bugs. World-model and robotics labs build exactly this kind of pipeline (episodes -> windows ->
normalised tensors), and a debugging round will expect you to audit it line by line.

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
  * `build_datasets(obs, actions, context, test_frac=0.25, seed=0)`: split, then standardise the
    observations with a per-feature mean and std computed on the TRAINING episodes only (over episodes
    and time; std is the population std plus 1e-8), apply the same transform to the test episodes, and
    window both splits. Actions are not normalised. Returns a dict with keys "train" and "test"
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

# >>> HIDE
HINTS = [
    "Feed the pipeline data whose values encode where they came from: obs[e, t] = 100 * e + t and "
    "actions[e, t] = 100 * e + t. Every bug then shows up as a wrong number you can read off.",
    "make_windows: for obs = arange(T), context 3, the first target must be 3 (the step AFTER the window). "
    "What does the code return? A target equal to the last input makes 'copy the input' a perfect model.",
    "split_episodes: two calls to rng.shuffle with the same Generator draw two DIFFERENT permutations "
    "(the generator's state advances). Draw one permutation and index both arrays with it.",
    "build_datasets: which data are the statistics computed on? Anything computed from the test episodes "
    "before the split is leakage. Split first, fit mean/std on obs_train, then transform both.",
]
# <<< HIDE


def split_episodes(
    obs: np.ndarray, actions: np.ndarray, test_frac: float, seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    rng = np.random.default_rng(seed)
    # ONE permutation, applied to both arrays, keeps obs[e] paired with actions[e].
    perm = rng.permutation(len(obs))
    obs, actions = obs[perm], actions[perm]
    n_test = int(round(test_frac * len(obs)))
    return obs[n_test:], actions[n_test:], obs[:n_test], actions[:n_test]
    # === STUB
    # rng = np.random.default_rng(seed)
    # obs, actions = obs.copy(), actions.copy()
    # rng.shuffle(obs)
    # rng.shuffle(actions)
    # n_test = int(round(test_frac * len(obs)))
    # return obs[n_test:], actions[n_test:], obs[:n_test], actions[:n_test]
    # <<< SOLUTION


def make_windows(
    obs: np.ndarray, actions: np.ndarray, context: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    E, T, _ = obs.shape
    xs, us, ys = [], [], []
    for e in range(E):
        for s in range(T - context):
            xs.append(obs[e, s : s + context])
            us.append(actions[e, s : s + context])
            # The window covers steps s .. s+K-1; the target is the NEXT step, s+K.
            ys.append(obs[e, s + context])
    return np.stack(xs), np.stack(us), np.stack(ys)
    # === STUB
    # E, T, _ = obs.shape
    # xs, us, ys = [], [], []
    # for e in range(E):
    #     for s in range(T - context):
    #         xs.append(obs[e, s : s + context])
    #         us.append(actions[e, s : s + context])
    #         ys.append(obs[e, s + context - 1])
    # return np.stack(xs), np.stack(us), np.stack(ys)
    # <<< SOLUTION


def build_datasets(
    obs: np.ndarray, actions: np.ndarray, context: int, test_frac: float = 0.25, seed: int = 0
) -> dict:
    # >>> SOLUTION
    # Split FIRST; everything fitted afterwards (here mean and std) sees the training episodes only.
    obs_tr, act_tr, obs_te, act_te = split_episodes(obs, actions, test_frac, seed)
    mean = obs_tr.mean(axis=(0, 1))
    std = obs_tr.std(axis=(0, 1)) + 1e-8
    obs_tr = (obs_tr - mean) / std
    obs_te = (obs_te - mean) / std
    return {
        "train": make_windows(obs_tr, act_tr, context),
        "test": make_windows(obs_te, act_te, context),
        "mean": mean,
        "std": std,
    }
    # === STUB
    # mean = obs.mean(axis=(0, 1))
    # std = obs.std(axis=(0, 1)) + 1e-8
    # obs = (obs - mean) / std
    # obs_tr, act_tr, obs_te, act_te = split_episodes(obs, actions, test_frac, seed)
    # return {
    #     "train": make_windows(obs_tr, act_tr, context),
    #     "test": make_windows(obs_te, act_te, context),
    #     "mean": mean,
    #     "std": std,
    # }
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. make_windows: target obs[e, s + K - 1] is the LAST INPUT frame, not the next one. "Predict the
#    input" is solved by the identity, so the loss collapses to ~0 within an epoch (the suspiciously
#    fast symptom) and the model learns nothing about dynamics or actions. Find it: windows of arange
#    data, or assert np.any(target != ctx_obs[:, -1]). Fix: obs[e, s + K].
# 2. split_episodes: rng.shuffle(obs); rng.shuffle(actions). Same generator, but the second call
#    continues the random stream, so it applies a different permutation: actions now belong to other
#    episodes. The model can only learn to ignore them ("predictions do not depend on the actions").
#    Find it: encode the episode id in both arrays and compare after the split. Fix: one permutation
#    perm = rng.permutation(E), then obs[perm], actions[perm] (or shuffle an index array).
# 3. build_datasets: mean and std computed on ALL episodes before the split: test information leaks
#    into the training inputs (the calibration symptom: edit a test episode, the training data move).
#    Here the effect on scores is small but systematic; with feature selection, target encoding, PCA or
#    vocabulary building the same mistake inflates test scores a lot. Find it: perturb the test
#    episodes and check that the training tensors do not change (a leakage test for any pipeline).
#    Fix: split, fit on train, transform both.
#
# Method
# * Synthetic "provenance" data (values that encode episode and time) turn every indexing bug into a
#   readable number.
# * Invariance tests: training data must be invariant to changes of the test data; windows must be
#   equivariant to time shifts.
# * Look at a few (input, target) pairs by eye before training anything.
#
# Follow-ups
# * Why split by episode rather than by window? Overlapping windows from one episode share frames:
#   a random window-level split leaks near-duplicates into the test set. For time series, split by time
#   (train on the past, test on the future), possibly with a gap.
# * Should actions be normalised? Often yes (with train statistics too), but remember to un-normalise
#   before sending them to the robot, and never normalise discrete actions.
# * Where else does leakage hide? Early stopping or hyper-parameter search on the test set; data
#   augmentation statistics; deduplication done after the split.
# Related: db05 (a world-model training step), db09 (off-by-one in advantage estimation).
# <<< HIDE
