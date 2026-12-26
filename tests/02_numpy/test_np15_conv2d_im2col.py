import numpy as np
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

# (N, C, H, W, F, KH, KW, stride, padding)
CONFIGS = [
    (1, 1, 4, 4, 1, 2, 2, 1, 0),
    (2, 3, 5, 5, 4, 3, 3, 1, 1),
    (2, 3, 7, 6, 2, 3, 3, 2, 1),
    (1, 2, 6, 7, 3, 3, 2, 2, 0),
    (3, 2, 5, 4, 2, 1, 1, 1, 0),
    (1, 3, 5, 5, 2, 5, 5, 1, 2),
    (2, 1, 9, 8, 2, 3, 3, 3, 2),
]


def naive_conv2d(x, w, b, stride, padding):
    N, C, H, W = x.shape
    Fo, _, KH, KW = w.shape
    xp = np.pad(x, ((0, 0), (0, 0), (padding, padding), (padding, padding)))
    OH = (H + 2 * padding - KH) // stride + 1
    OW = (W + 2 * padding - KW) // stride + 1
    out = np.zeros((N, Fo, OH, OW))
    for n in range(N):
        for f in range(Fo):
            for i in range(OH):
                for j in range(OW):
                    patch = xp[n, :, i * stride : i * stride + KH, j * stride : j * stride + KW]
                    out[n, f, i, j] = np.sum(patch * w[f]) + (0.0 if b is None else b[f])
    return out


def test_docstring_examples():
    x = np.arange(16.0).reshape(1, 1, 4, 4)
    np.testing.assert_allclose(m.max_pool2d(x), [[[[5, 7], [13, 15]]]])
    np.testing.assert_allclose(m.conv2d(x, np.ones((1, 1, 2, 2)), stride=2), [[[[10, 18], [42, 50]]]])
    np.testing.assert_allclose(m.im2col(x, 2, 2, stride=2)[0, 0, 0], [0, 1, 4, 5])


def test_im2col_shape_and_content():
    rng = np.random.default_rng(0)
    for N, C, H, W, _, KH, KW, s, p in CONFIGS:
        x = rng.normal(size=(N, C, H, W))
        cols = m.im2col(x, KH, KW, stride=s, padding=p)
        OH, OW = (H + 2 * p - KH) // s + 1, (W + 2 * p - KW) // s + 1
        assert cols.shape == (N, OH, OW, C * KH * KW), (
            f"im2col shape {cols.shape}, expected {(N, OH, OW, C * KH * KW)} for x {x.shape}, "
            f"kernel ({KH}, {KW}), stride {s}, padding {p}"
        )
        xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
        for n, i, j in [(0, 0, 0), (N - 1, OH - 1, OW - 1), (0, OH // 2, OW - 1)]:
            want = xp[n, :, i * s : i * s + KH, j * s : j * s + KW].ravel()
            np.testing.assert_allclose(cols[n, i, j], want, err_msg=f"cols[{n}, {i}, {j}] (order must be c, u, v)")


def test_conv2d_matches_naive_loops():
    rng = np.random.default_rng(1)
    for N, C, H, W, Fo, KH, KW, s, p in CONFIGS:
        x = rng.normal(size=(N, C, H, W))
        w = rng.normal(size=(Fo, C, KH, KW))
        b = rng.normal(size=Fo)
        got = m.conv2d(x, w, b, stride=s, padding=p)
        want = naive_conv2d(x, w, b, s, p)
        assert got.shape == want.shape, f"conv2d output shape {got.shape}, expected {want.shape} (stride {s}, pad {p})"
        np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-10,
                                   err_msg=f"x {x.shape}, w {w.shape}, stride {s}, padding {p}")


def test_conv2d_matches_torch():
    rng = np.random.default_rng(2)
    for N, C, H, W, Fo, KH, KW, s, p in CONFIGS:
        x = rng.normal(size=(N, C, H, W))
        w = rng.normal(size=(Fo, C, KH, KW))
        b = rng.normal(size=Fo)
        want = F.conv2d(torch.from_numpy(x), torch.from_numpy(w), torch.from_numpy(b), stride=s, padding=p).numpy()
        np.testing.assert_allclose(m.conv2d(x, w, b, stride=s, padding=p), want, rtol=1e-10, atol=1e-10)


def test_conv2d_without_bias():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(2, 3, 6, 6))
    w = rng.normal(size=(4, 3, 3, 3))
    want = F.conv2d(torch.from_numpy(x), torch.from_numpy(w), padding=1).numpy()
    np.testing.assert_allclose(m.conv2d(x, w, None, padding=1), want, rtol=1e-10, atol=1e-10)
    np.testing.assert_allclose(m.conv2d(x, w, padding=1), want, rtol=1e-10, atol=1e-10)


def test_one_by_one_conv_is_a_channel_matmul():
    rng = np.random.default_rng(4)
    x = rng.normal(size=(2, 5, 3, 4))
    w = rng.normal(size=(6, 5, 1, 1))
    want = np.einsum("nchw,fc->nfhw", x, w[:, :, 0, 0])
    np.testing.assert_allclose(m.conv2d(x, w), want, rtol=1e-10, atol=1e-12)


def test_max_pool_matches_torch():
    rng = np.random.default_rng(5)
    for shape, k, s in [((2, 3, 4, 6), 2, 2), ((1, 2, 5, 7), 2, 2), ((2, 1, 7, 7), 3, 2), ((1, 2, 5, 5), 3, 1)]:
        x = rng.normal(size=shape)
        want = F.max_pool2d(torch.from_numpy(x), kernel_size=k, stride=s).numpy()
        got = m.max_pool2d(x, kernel=k, stride=s)
        assert got.shape == want.shape, f"max_pool2d{shape}, kernel {k}, stride {s}: shape {got.shape}, expected {want.shape}"
        np.testing.assert_allclose(got, want, err_msg=f"x {shape}, kernel {k}, stride {s}")


def test_max_pool_default_and_negative_inputs():
    x = -np.abs(np.random.default_rng(6).normal(size=(1, 1, 4, 4))) - 1.0  # all < -1
    want = F.max_pool2d(torch.from_numpy(x), 2, 2).numpy()
    got = m.max_pool2d(x)
    np.testing.assert_allclose(got, want, err_msg="all-negative input: do not start the max from 0")
