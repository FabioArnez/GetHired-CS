import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def provenance_data(E=8, T=7, F=2, A=3):
    """obs[e, t, f] = 1000 e + 10 t + f and actions[e, t, a] = 1000 e + 10 t + a + 0.5:
    every number says which episode and step it came from."""
    e = np.arange(E)[:, None, None]
    t = np.arange(T)[None, :, None]
    obs = 1000.0 * e + 10.0 * t + np.arange(F)[None, None, :]
    actions = 1000.0 * e + 10.0 * t + np.arange(A)[None, None, :] + 0.5
    return obs, actions


def random_data(E=12, T=9, F=3, A=2, seed=0):
    rng = np.random.default_rng(seed)
    drift = rng.normal(size=(E, 1, F)) * 3.0
    obs = np.cumsum(rng.normal(size=(E, T, F)), axis=1) + drift + 5.0
    actions = rng.normal(size=(E, T, A))
    return obs, actions


# ---------------------------------------------------------------- make_windows


def test_windows_on_arange():
    obs = np.arange(6, dtype=float).reshape(1, 6, 1)  # one episode: 0, 1, 2, 3, 4, 5
    actions = 10 + np.arange(6, dtype=float).reshape(1, 6, 1)
    x, u, y = m.make_windows(obs, actions, context=3)
    assert x.shape == (3, 3, 1) and u.shape == (3, 3, 1) and y.shape == (3, 1), (x.shape, u.shape, y.shape)
    np.testing.assert_array_equal(x[:, :, 0], [[0, 1, 2], [1, 2, 3], [2, 3, 4]])
    np.testing.assert_array_equal(u[:, :, 0], [[10, 11, 12], [11, 12, 13], [12, 13, 14]])
    np.testing.assert_array_equal(y[:, 0], [3, 4, 5], err_msg="the target is the observation AFTER the window")


def test_windows_several_episodes():
    obs, actions = provenance_data(E=3, T=5, F=2, A=1)
    K = 2
    x, u, y = m.make_windows(obs, actions, context=K)
    assert x.shape == (3 * 3, K, 2) and y.shape == (9, 2), (x.shape, y.shape)
    i = 0
    for e in range(3):
        for s in range(5 - K):
            np.testing.assert_array_equal(x[i], obs[e, s : s + K], err_msg=f"window {i} (episode {e}, start {s})")
            np.testing.assert_array_equal(u[i], actions[e, s : s + K])
            np.testing.assert_array_equal(y[i], obs[e, s + K], err_msg=f"target {i} (episode {e}, start {s})")
            i += 1


def test_targets_never_equal_the_last_input():
    obs, actions = random_data()
    x, _, y = m.make_windows(obs, actions, context=4)
    assert not np.any(np.all(np.isclose(y, x[:, -1]), axis=1)), "a target equals the last frame of its window"


# ---------------------------------------------------------------- split_episodes


def test_split_keeps_obs_and_actions_paired():
    obs, actions = provenance_data(E=8)
    o_tr, a_tr, o_te, a_te = m.split_episodes(obs, actions, test_frac=0.25, seed=3)
    for o, a, name in [(o_tr, a_tr, "train"), (o_te, a_te, "test")]:
        ep_obs = (o[:, 0, 0] // 1000).astype(int)
        ep_act = (a[:, 0, 0] // 1000).astype(int)
        np.testing.assert_array_equal(ep_obs, ep_act, err_msg=f"{name}: obs and actions from different episodes")


def test_split_sizes_disjoint_and_complete():
    obs, actions = provenance_data(E=8)
    o_tr, a_tr, o_te, a_te = m.split_episodes(obs, actions, test_frac=0.25, seed=0)
    assert len(o_te) == len(a_te) == 2 and len(o_tr) == len(a_tr) == 6, (len(o_tr), len(o_te))
    ids_tr = set((o_tr[:, 0, 0] // 1000).astype(int))
    ids_te = set((o_te[:, 0, 0] // 1000).astype(int))
    assert not ids_tr & ids_te, f"episodes in both splits: {ids_tr & ids_te}"
    assert ids_tr | ids_te == set(range(8))


def test_split_is_seeded_and_shuffles():
    obs, actions = provenance_data(E=20)
    a = m.split_episodes(obs, actions, 0.25, seed=1)
    b = m.split_episodes(obs, actions, 0.25, seed=1)
    for u, v in zip(a, b):
        np.testing.assert_array_equal(u, v, err_msg="same seed must give the same split")
    test_sets = {tuple(sorted((m.split_episodes(obs, actions, 0.25, seed=s)[2][:, 0, 0] // 1000).astype(int)))
                 for s in range(5)}
    assert len(test_sets) > 1, "different seeds should give different splits"


def test_split_does_not_modify_inputs():
    obs, actions = provenance_data(E=8)
    obs0, actions0 = obs.copy(), actions.copy()
    m.split_episodes(obs, actions, 0.25, seed=0)
    np.testing.assert_array_equal(obs, obs0)
    np.testing.assert_array_equal(actions, actions0)


# ---------------------------------------------------------------- build_datasets


def test_statistics_come_from_training_episodes():
    obs, actions = random_data()
    d = m.build_datasets(obs, actions, context=3, test_frac=0.25, seed=0)
    o_tr, _, _, _ = m.split_episodes(obs, actions, 0.25, seed=0)
    np.testing.assert_allclose(d["mean"], o_tr.mean(axis=(0, 1)), rtol=1e-10, atol=1e-10)
    np.testing.assert_allclose(d["std"], o_tr.std(axis=(0, 1)) + 1e-8, rtol=1e-10, atol=1e-10)


def test_training_data_do_not_depend_on_test_episodes():
    obs, actions = random_data()
    ids = np.arange(len(obs), dtype=float)[:, None, None] * np.ones((1, obs.shape[1], 1))
    test_eps = m.split_episodes(ids, ids, 0.25, seed=0)[2][:, 0, 0].astype(int)
    obs2 = obs.copy()
    obs2[test_eps] = obs2[test_eps] * 3.0 + 40.0  # "recalibrate" the test episodes only
    d1 = m.build_datasets(obs, actions, context=3, test_frac=0.25, seed=0)
    d2 = m.build_datasets(obs2, actions, context=3, test_frac=0.25, seed=0)
    for part, name in zip(range(3), ("ctx_obs", "ctx_act", "target")):
        np.testing.assert_allclose(d1["train"][part], d2["train"][part], rtol=1e-10, atol=1e-10,
                                   err_msg=f"train {name} changed when only TEST episodes changed")


def test_end_to_end_values():
    obs, actions = random_data()
    K = 3
    d = m.build_datasets(obs, actions, context=K, test_frac=0.25, seed=0)
    o_tr, a_tr, o_te, a_te = m.split_episodes(obs, actions, 0.25, seed=0)
    mean, std = o_tr.mean(axis=(0, 1)), o_tr.std(axis=(0, 1)) + 1e-8
    for split, o, a in [("train", o_tr, a_tr), ("test", o_te, a_te)]:
        x, u, y = d[split]
        z = (o - mean) / std
        n = len(o) * (o.shape[1] - K)
        assert x.shape == (n, K, obs.shape[2]) and y.shape == (n, obs.shape[2]), (split, x.shape, y.shape)
        np.testing.assert_allclose(x[0], z[0, :K], rtol=1e-8, atol=1e-8, err_msg=f"{split} first window")
        np.testing.assert_allclose(y[0], z[0, K], rtol=1e-8, atol=1e-8, err_msg=f"{split} first target")
        np.testing.assert_allclose(u[-1], a[-1, -K - 1 : -1], rtol=1e-12, err_msg=f"{split} last action window")
        np.testing.assert_allclose(y[-1], z[-1, -1], rtol=1e-8, atol=1e-8, err_msg=f"{split} last target")
    x_tr = d["train"][0]
    assert abs(x_tr.mean()) < 0.5, "normalized training observations should be roughly centered"
