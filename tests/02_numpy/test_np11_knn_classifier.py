from collections import Counter

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

X_EX = np.array([[0.0], [1.0], [3.0], [4.0]])
Y_EX = np.array([5, 2, 2, 5])


def vote(labels):
    counts = Counter(int(v) for v in labels)
    best = max(counts.values())
    return min(label for label, c in counts.items() if c == best)  # tie -> smallest label


def loop_knn(X_train, y_train, X_test, k):
    out = []
    for x in X_test:
        d = [np.sum((x - xt) ** 2) for xt in X_train]
        nearest = np.argsort(d, kind="stable")[:k]
        out.append(vote(y_train[nearest]))
    return np.array(out)


def test_docstring_examples():
    got = m.majority_vote(np.array([[2, 1, 2], [3, 1, 1], [0, 4, 4], [5, 1, 3]]), 6)
    np.testing.assert_array_equal(got, [2, 1, 4, 1])
    np.testing.assert_array_equal(m.knn_predict(X_EX, Y_EX, np.array([[0.4], [2.9]]), k=1), [5, 2])
    np.testing.assert_array_equal(m.knn_predict(X_EX, Y_EX, np.array([[0.4]]), k=2), [2],
                                  err_msg="vote tie between labels 5 and 2 must return the smaller label, 2")
    np.testing.assert_array_equal(m.knn_predict(X_EX, Y_EX, np.array([[2.1]]), k=4), [2])


def test_pairwise_sq_dists():
    rng = np.random.default_rng(0)
    A, B = rng.normal(size=(6, 3)), rng.normal(size=(4, 3))
    got = m.pairwise_sq_dists(A, B)
    assert got.shape == (6, 4), f"expected (len(A), len(B)) = (6, 4), got {got.shape}"
    want = np.array([[np.sum((a - b) ** 2) for b in B] for a in A])
    np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-12)


def test_majority_vote_random_with_ties():
    rng = np.random.default_rng(1)
    for k in (1, 2, 3, 4, 6):
        labels = rng.integers(0, 4, size=(50, k))
        got = m.majority_vote(labels, 4)
        assert got.shape == (50,), f"majority_vote on (50, {k}) should return (50,), got {got.shape}"
        want = [vote(row) for row in labels]
        np.testing.assert_array_equal(got, want, err_msg=f"k={k}: most frequent label, ties -> smallest label")


def test_majority_vote_repeated_labels_accumulate():
    got = m.majority_vote(np.array([[3, 3, 3, 0, 1], [2, 2, 0, 0, 0]]), 4)
    np.testing.assert_array_equal(got, [3, 0], err_msg="counts must add up repeated labels (np.add.at, not +=)")


def test_knn_matches_brute_force():
    rng = np.random.default_rng(2)
    X_train = rng.normal(size=(40, 3))
    y_train = rng.choice([1, 4, 7], size=40)  # labels with gaps
    X_test = rng.normal(size=(15, 3))
    for k in (1, 2, 3, 5, 8, 40):
        got = m.knn_predict(X_train, y_train, X_test, k)
        assert got.shape == (15,), f"knn_predict should return (M,) = (15,), got {got.shape}"
        np.testing.assert_array_equal(got, loop_knn(X_train, y_train, X_test, k), err_msg=f"k={k}")


def test_k1_on_training_points_returns_their_labels():
    rng = np.random.default_rng(3)
    X, y = rng.normal(size=(25, 2)), rng.integers(0, 3, size=25)
    np.testing.assert_array_equal(m.knn_predict(X, y, X, 1), y)


def test_k_equals_n_predicts_global_majority():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(9, 2))
    y = np.array([0, 2, 2, 1, 2, 0, 1, 0, 1])  # 0, 1 and 2 each appear 3 times: tie -> 0
    np.testing.assert_array_equal(m.knn_predict(X, y, rng.normal(size=(5, 2)), 9), [0] * 5)


def test_separable_classes():
    rng = np.random.default_rng(5)
    X_train = np.concatenate([rng.normal(size=(20, 2)), rng.normal(size=(20, 2)) + 8.0])
    y_train = np.repeat([0, 1], 20)
    X_test = np.concatenate([rng.normal(size=(10, 2)), rng.normal(size=(10, 2)) + 8.0])
    np.testing.assert_array_equal(m.knn_predict(X_train, y_train, X_test, 5), np.repeat([0, 1], 10))
