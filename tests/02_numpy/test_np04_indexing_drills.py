import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

X_EX = np.array([[1.0, 5.0, 3.0], [4.0, 0.0, 2.0]])


def loop_ranks(x):
    """Rank = number of entries that come before x[i]: smaller, or equal and earlier."""
    x = np.asarray(x)
    if x.ndim > 1:
        return np.stack([loop_ranks(row) for row in x])
    n = len(x)
    return np.array([sum(1 for j in range(n) if x[j] < x[i] or (x[j] == x[i] and j < i)) for i in range(n)])


def test_gather_examples():
    np.testing.assert_array_equal(m.gather(X_EX, np.array([1, 0])), [5.0, 4.0])
    np.testing.assert_array_equal(m.gather(X_EX, np.array([[2, 2], [1, 0]])), [[3.0, 3.0], [0.0, 4.0]])


def test_gather_random_against_loop():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(6, 9))
    idx1 = rng.integers(0, 9, size=6)
    got = m.gather(X, idx1)
    assert got.shape == (6,), f"gather with idx of shape (6,) should return (6,), got {got.shape} (X[:, idx]?)"
    np.testing.assert_array_equal(got, [X[i, idx1[i]] for i in range(6)])
    idx2 = rng.integers(0, 9, size=(6, 4))
    got = m.gather(X, idx2)
    assert got.shape == (6, 4), f"gather with idx of shape (6, 4) should return (6, 4), got {got.shape}"
    np.testing.assert_array_equal(got, [[X[i, idx2[i, j]] for j in range(4)] for i in range(6)])


def test_topk_example():
    vals, idx = m.topk(X_EX, 2)
    np.testing.assert_array_equal(vals, [[5.0, 3.0], [4.0, 2.0]])
    np.testing.assert_array_equal(idx, [[1, 2], [0, 2]])


def test_topk_random_sorted_descending():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(8, 20))
    for k in (1, 3, 7, 20):
        vals, idx = m.topk(X, k)
        assert vals.shape == (8, k) and idx.shape == (8, k), f"k={k}: shapes {vals.shape}, {idx.shape}, expected (8, {k})"
        want_idx = np.argsort(-X, axis=1)[:, :k]  # no ties in continuous data
        np.testing.assert_array_equal(idx, want_idx, err_msg=f"k={k}: indices must be sorted by value, descending")
        np.testing.assert_array_equal(vals, np.take_along_axis(X, want_idx, axis=1), err_msg=f"k={k}")


def test_topk_with_ties_accepts_any_valid_indices():
    X = np.array([[1.0, 3.0, 3.0, 2.0], [7.0, 7.0, 7.0, 7.0]])
    vals, idx = m.topk(X, 2)
    np.testing.assert_array_equal(vals, [[3.0, 3.0], [7.0, 7.0]])
    assert set(idx[0]) == {1, 2}, f"row 0 top-2 indices must be {{1, 2}}, got {idx[0]}"
    for i in range(2):
        assert len(set(idx[i])) == 2, f"row {i}: indices must be distinct, got {idx[i]}"
        np.testing.assert_array_equal(X[i, idx[i]], vals[i], err_msg="values must equal X at the returned indices")


def test_ranks_example_and_ties():
    np.testing.assert_array_equal(m.ranks(np.array([30, 10, 20, 10])), [3, 0, 2, 1])
    np.testing.assert_array_equal(m.ranks(np.array([5.0])), [0])
    np.testing.assert_array_equal(m.ranks(np.array([2.0, 2.0, 2.0])), [0, 1, 2])


def test_ranks_random_with_many_ties():
    rng = np.random.default_rng(2)
    x = rng.integers(0, 5, size=300)  # lots of ties: an unstable argsort breaks them randomly
    got = m.ranks(x)
    np.testing.assert_array_equal(got, loop_ranks(x), err_msg="ties must be ranked by position (argsort kind='stable')")
    X = rng.normal(size=(4, 7))  # 2-D: rank each row independently
    got = m.ranks(X)
    assert got.shape == X.shape, f"ranks of a (4, 7) array should have shape (4, 7), got {got.shape}"
    np.testing.assert_array_equal(got, loop_ranks(X))


def test_rows_without_nan():
    X = np.array([[1.0, np.nan], [2.0, 3.0], [4.0, 5.0], [np.nan, np.nan]])
    np.testing.assert_array_equal(m.rows_without_nan(X), [[2.0, 3.0], [4.0, 5.0]])
    got = m.rows_without_nan(np.full((3, 2), np.nan))
    assert got.shape == (0, 2), f"no clean rows: expected shape (0, 2), got {got.shape}"
    clean = np.arange(6.0).reshape(3, 2)
    np.testing.assert_array_equal(m.rows_without_nan(clean), clean)


def test_fill_nan_with_row_mean():
    X = np.array([[1.0, np.nan, 3.0], [np.nan, np.nan, np.nan], [np.nan, 4.0, np.nan], [1.0, 2.0, 6.0]])
    before = X.copy()
    got = m.fill_nan_with_row_mean(X)
    want = [[1.0, 2.0, 3.0], [0.0, 0.0, 0.0], [4.0, 4.0, 4.0], [1.0, 2.0, 6.0]]
    np.testing.assert_allclose(got, want, err_msg="each NaN -> mean of the valid entries of its row; all-NaN row -> 0")
    np.testing.assert_array_equal(X, before, err_msg="fill_nan_with_row_mean modified its input X: work on a copy")


def test_fill_nan_random_against_loop():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(10, 6))
    X[rng.random(X.shape) < 0.3] = np.nan
    want = X.copy()
    for i in range(len(X)):
        valid = X[i][~np.isnan(X[i])]
        want[i][np.isnan(X[i])] = valid.mean() if len(valid) else 0.0
    np.testing.assert_allclose(m.fill_nan_with_row_mean(X), want, rtol=1e-12)
