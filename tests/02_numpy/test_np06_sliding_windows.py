import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

X5 = np.array([1.0, 2.0, 3.0, 4.0, 5.0])


def loop_corr1d(x, k, stride=1, padding=0):
    xp = np.concatenate([np.zeros(padding), x, np.zeros(padding)])
    K = len(k)
    return np.array([sum(xp[i + j] * k[j] for j in range(K)) for i in range(0, len(xp) - K + 1, stride)])


def test_docstring_examples():
    np.testing.assert_allclose(m.moving_average(X5, 2), [1.5, 2.5, 3.5, 4.5])
    np.testing.assert_array_equal(m.windows(X5, 3, stride=2), [[1.0, 2.0, 3.0], [3.0, 4.0, 5.0]])
    np.testing.assert_allclose(m.corr1d(X5, np.array([1.0, 0.0, -1.0])), [-2.0, -2.0, -2.0])
    np.testing.assert_allclose(m.corr1d(X5, np.array([1.0, 1.0]), stride=2, padding=1), [1.0, 5.0, 9.0])
    np.testing.assert_allclose(m.conv1d(X5, np.array([1.0, 0.0, -1.0])), [2.0, 2.0, 2.0])


def test_moving_average_against_loop():
    x = np.random.default_rng(0).normal(size=50)
    for w in (1, 2, 7, 50):
        got = m.moving_average(x, w)
        assert got.shape == (51 - w,), f"moving_average(n=50, w={w}) should have length {51 - w}, got {got.shape}"
        want = np.array([x[i : i + w].mean() for i in range(51 - w)])
        np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-12, err_msg=f"w={w}")


def test_moving_average_integer_input():
    got = m.moving_average(np.arange(6), 4)  # int array: result must still be exact floats
    np.testing.assert_allclose(got, [1.5, 2.5, 3.5])


def test_windows_values_and_shape():
    x = np.arange(10.0)
    for w, s in [(3, 1), (4, 2), (3, 3), (10, 1), (1, 4)]:
        got = m.windows(x, w, stride=s)
        L = (10 - w) // s + 1
        assert got.shape == (L, w), f"windows(n=10, w={w}, stride={s}) should be ({L}, {w}), got {got.shape}"
        want = np.array([x[i * s : i * s + w] for i in range(L)])
        np.testing.assert_array_equal(got, want, err_msg=f"w={w}, stride={s}")


def test_windows_is_a_view():
    x = np.arange(12.0)
    got = m.windows(x, 4, stride=2)
    assert np.shares_memory(got, x), "windows should return a view of x (no copy): use sliding_window_view"


def test_corr1d_against_loop():
    rng = np.random.default_rng(1)
    x = rng.normal(size=17)
    for K, s, p in [(3, 1, 0), (4, 2, 0), (5, 3, 2), (1, 1, 0), (17, 1, 0), (3, 2, 1), (6, 4, 3)]:
        k = rng.normal(size=K)
        got = m.corr1d(x, k, stride=s, padding=p)
        L = (17 + 2 * p - K) // s + 1
        assert got.shape == (L,), f"corr1d(n=17, K={K}, stride={s}, padding={p}): length {got.shape}, expected {L}"
        np.testing.assert_allclose(got, loop_corr1d(x, k, s, p), rtol=1e-10, atol=1e-12,
                                   err_msg=f"K={K}, stride={s}, padding={p}")


def test_corr1d_matches_np_correlate():
    rng = np.random.default_rng(2)
    x, k = rng.normal(size=20), rng.normal(size=4)  # asymmetric kernel: flipping it would be wrong
    np.testing.assert_allclose(m.corr1d(x, k), np.correlate(x, k, mode="valid"), rtol=1e-10, atol=1e-12,
                               err_msg="cross-correlation does NOT flip the kernel")


def test_conv1d_matches_np_convolve():
    rng = np.random.default_rng(3)
    for n, K in [(20, 4), (9, 1), (8, 8), (15, 5)]:
        x, k = rng.normal(size=n), rng.normal(size=K)
        got = m.conv1d(x, k)
        np.testing.assert_allclose(got, np.convolve(x, k, mode="valid"), rtol=1e-10, atol=1e-12,
                                   err_msg=f"conv1d(n={n}, K={K}) should equal np.convolve(x, k, 'valid')")
