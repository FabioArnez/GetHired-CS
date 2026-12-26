from collections import Counter

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

X_EX = np.array([[0.0, 0.0], [0.0, 1.0], [10.0, 0.0], [10.0, 1.0]])


def make_blobs(seed, centres, n_per=30, std=1.0):
    rng = np.random.default_rng(seed)
    centres = np.asarray(centres, dtype=float)
    X = np.concatenate([c + std * rng.normal(size=(n_per, centres.shape[1])) for c in centres])
    y = np.repeat(np.arange(len(centres)), n_per)
    return X, y


def same_partition(a, b):
    """True if labelings a and b define the same clusters (up to renaming the labels)."""
    pairs = set(zip(a.tolist(), b.tolist()))
    return len(pairs) == len(set(a.tolist())) == len(set(b.tolist()))


def test_docstring_examples():
    C = np.array([[0.0, 0.5], [10.0, 0.5]])
    np.testing.assert_array_equal(m.assign(X_EX, C), [0, 0, 1, 1])
    got = m.update_centres(X_EX, np.array([0, 0, 1, 1]), np.zeros((3, 2)))
    np.testing.assert_allclose(got, [[0.0, 0.5], [10.0, 0.5], [0.0, 0.0]])
    np.testing.assert_allclose(m.inertia(X_EX, C, np.array([0, 0, 1, 1])), 1.0)
    C, labels, value = m.kmeans(X_EX, 2, np.random.default_rng(0))
    got = sorted(map(tuple, np.round(C, 10)))
    assert got == [(0.0, 0.5), (10.0, 0.5)], f"kmeans on the 4-point example found centres {got}"
    np.testing.assert_allclose(value, 1.0)


def test_assign_matches_loop():
    rng = np.random.default_rng(0)
    X, C = rng.normal(size=(40, 3)), rng.normal(size=(5, 3))
    got = m.assign(X, C)
    assert got.shape == (40,), f"assign should return one label per point (40,), got {got.shape}"
    want = [int(np.argmin([np.sum((x - c) ** 2) for c in C])) for x in X]
    np.testing.assert_array_equal(got, want)


def test_update_centres_matches_loop_and_keeps_empty_cluster():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(30, 2))
    labels = rng.choice([0, 1, 3], size=30)  # cluster 2 (and 4) are empty
    C_old = rng.normal(size=(5, 2))
    got = m.update_centres(X, labels, C_old.copy())
    assert got.shape == (5, 2), f"update_centres should return (k, d) = (5, 2), got {got.shape}"
    for j in (0, 1, 3):
        np.testing.assert_allclose(got[j], X[labels == j].mean(axis=0), rtol=1e-12,
                                   err_msg=f"centre {j} should be the mean of its points (repeated labels must accumulate)")
    for j in (2, 4):
        np.testing.assert_allclose(got[j], C_old[j], err_msg=f"cluster {j} is empty: it must keep its old centre")


def test_inertia_matches_loop():
    rng = np.random.default_rng(2)
    X, C = rng.normal(size=(25, 3)), rng.normal(size=(4, 3))
    labels = rng.integers(0, 4, size=25)  # any labels, not necessarily the nearest
    want = sum(np.sum((X[i] - C[labels[i]]) ** 2) for i in range(25))
    np.testing.assert_allclose(m.inertia(X, C, labels), want, rtol=1e-12)


def test_kmeans_pp_returns_rows_of_x():
    X, _ = make_blobs(3, [[0, 0], [5, 5]], n_per=10)
    C = m.kmeans_pp_init(X, 4, np.random.default_rng(0))
    assert C.shape == (4, 2), f"kmeans_pp_init(X, 4, rng) should return (4, 2), got {C.shape}"
    for c in C:
        assert np.min(np.sum((X - c) ** 2, axis=1)) == 0.0, f"centre {c} is not a row of X"
    assert len({tuple(c) for c in C}) == 4, "k-means++ never picks the same point twice (its D^2 is 0)"


def test_kmeans_pp_never_repeats_a_point():
    # Only two distinct points: after the first centre, the other point is the only one with D^2 > 0.
    X = np.array([[0.0, 0.0]] * 5 + [[1.0, 1.0]] * 5)
    for seed in range(10):
        C = m.kmeans_pp_init(X, 2, np.random.default_rng(seed))
        got = sorted(map(tuple, C))
        assert got == [(0.0, 0.0), (1.0, 1.0)], f"seed {seed}: centres {got}; sample with probability ~ D^2"


def test_kmeans_pp_spreads_over_far_blobs():
    X, y = make_blobs(4, [[0, 0], [1000, 0], [0, 1000]], n_per=20)
    for seed in range(20):
        C = m.kmeans_pp_init(X, 3, np.random.default_rng(seed))
        blob_of_centre = {int(y[np.argmin(np.sum((X - c) ** 2, axis=1))]) for c in C}
        assert blob_of_centre == {0, 1, 2}, (
            f"seed {seed}: k-means++ put centres in blobs {sorted(blob_of_centre)}; with D^2 sampling "
            "each far-apart blob should get one (uniform sampling fails this ~78% of the time)"
        )


def test_kmeans_pp_samples_proportional_to_squared_distance():
    # 1-D points 0, 1, 3 and k = 2. Exact pair probabilities under D^2 sampling:
    # {0,1}: 0.1, {0,3}: 0.531, {1,3}: 0.369  (D sampling would give 0.45 for {0,3}; uniform 1/3).
    X = np.array([[0.0], [1.0], [3.0]])
    rng = np.random.default_rng(123)
    n = 5000
    counts = Counter(tuple(sorted(m.kmeans_pp_init(X, 2, rng)[:, 0].tolist())) for _ in range(n))
    want = {(0.0, 1.0): 0.1, (0.0, 3.0): (0.9 + 9 / 13) / 3, (1.0, 3.0): (0.8 + 4 / 13) / 3}
    for pair, p in want.items():
        freq = counts[pair] / n
        assert abs(freq - p) < 0.035, (
            f"pair {pair} chosen with frequency {freq:.3f}, expected {p:.3f}: "
            "the next centre must be sampled with probability proportional to D(x)^2"
        )


def test_kmeans_recovers_blobs():
    X, y = make_blobs(5, [[0, 0], [100, 0], [0, 100]], n_per=30)
    C, labels, value = m.kmeans(X, 3, np.random.default_rng(0))
    assert C.shape == (3, 2) and labels.shape == (90,), f"shapes: C {C.shape}, labels {labels.shape}"
    assert same_partition(labels, y), "kmeans should recover three well-separated blobs (up to label names)"
    np.testing.assert_allclose(value, m.inertia(X, C, labels), rtol=1e-12, err_msg="returned inertia is inconsistent")


def test_kmeans_result_is_a_fixed_point():
    X, _ = make_blobs(6, [[0, 0], [3, 0], [0, 3], [3, 3]], n_per=25, std=1.2)  # overlapping blobs
    C, labels, _ = m.kmeans(X, 4, np.random.default_rng(1))
    np.testing.assert_array_equal(labels, m.assign(X, C), err_msg="returned labels must equal assign(X, C)")
    np.testing.assert_allclose(C, m.update_centres(X, labels, C), atol=1e-12,
                               err_msg="at convergence each centre is the mean of its points")


def test_kmeans_single_cluster():
    X = np.random.default_rng(7).normal(size=(20, 3))
    C, labels, value = m.kmeans(X, 1, np.random.default_rng(0))
    np.testing.assert_allclose(C[0], X.mean(axis=0), rtol=1e-12, atol=1e-14)
    np.testing.assert_array_equal(labels, 0)
    np.testing.assert_allclose(value, ((X - X.mean(axis=0)) ** 2).sum(), rtol=1e-12)
