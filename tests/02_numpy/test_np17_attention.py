import numpy as np
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def t64(a):
    return torch.from_numpy(np.ascontiguousarray(a))


def random_mask(rng, shape):
    mask = rng.uniform(size=shape) < 0.6
    mask[..., 0] = True  # every query can see at least one key (torch gives nan otherwise)
    return mask


def test_docstring_examples():
    np.testing.assert_allclose(m.softmax(np.array([0.0, -np.inf])), [1.0, 0.0])
    np.testing.assert_array_equal(m.causal_mask(3), np.array([[1, 0, 0], [1, 1, 0], [1, 1, 1]], dtype=bool))
    q = k = np.zeros((2, 4))
    v = np.array([[1.0, 2.0], [3.0, 4.0]])
    out, w = m.scaled_dot_product_attention(q, k, v)
    np.testing.assert_allclose(out, [[2.0, 3.0], [2.0, 3.0]])
    np.testing.assert_allclose(w, 0.5)


def test_softmax_stable_and_fully_masked_rows():
    x = np.array([[1000.0, 1000.0, -np.inf], [-np.inf, -np.inf, -np.inf], [1.0, 2.0, 3.0]])
    got = m.softmax(x, axis=-1)
    assert np.all(np.isfinite(got)), f"softmax gave {got}: subtract the max, and guard all -inf rows"
    np.testing.assert_allclose(got[0], [0.5, 0.5, 0.0])
    np.testing.assert_allclose(got[1], [0.0, 0.0, 0.0], err_msg="an all -inf row must give all zeros")
    np.testing.assert_allclose(got[2], torch.softmax(t64(x[2]), 0).numpy(), rtol=1e-12)
    y = np.random.default_rng(0).normal(size=(3, 4, 5))
    np.testing.assert_allclose(m.softmax(y, axis=1), torch.softmax(t64(y), 1).numpy(), rtol=1e-12)


def test_causal_mask():
    for T in (1, 4, 7):
        got = m.causal_mask(T)
        assert got.dtype == bool and got.shape == (T, T), f"causal_mask({T}): need a ({T}, {T}) bool array"
        np.testing.assert_array_equal(got, np.tril(np.ones((T, T), dtype=bool)))


def test_sdpa_matches_torch_without_mask():
    rng = np.random.default_rng(1)
    q, k, v = rng.normal(size=(2, 3, 5, 4)), rng.normal(size=(2, 3, 6, 4)), rng.normal(size=(2, 3, 6, 3))
    out, w = m.scaled_dot_product_attention(q, k, v)
    assert out.shape == (2, 3, 5, 3) and w.shape == (2, 3, 5, 6), f"shapes out {out.shape}, weights {w.shape}"
    want = F.scaled_dot_product_attention(t64(q), t64(k), t64(v)).numpy()
    np.testing.assert_allclose(out, want, rtol=1e-10, atol=1e-12)
    want_w = torch.softmax(t64(q) @ t64(k).transpose(-2, -1) / 2.0, dim=-1).numpy()  # sqrt(4) = 2
    np.testing.assert_allclose(w, want_w, rtol=1e-10, atol=1e-12)


def test_sdpa_matches_torch_with_mask():
    rng = np.random.default_rng(2)
    q, k, v = rng.normal(size=(2, 4, 3)), rng.normal(size=(2, 5, 3)), rng.normal(size=(2, 5, 2))
    for mask in (random_mask(rng, (2, 4, 5)), random_mask(rng, (4, 5))):  # full shape and broadcast
        out, w = m.scaled_dot_product_attention(q, k, v, mask)
        want = F.scaled_dot_product_attention(t64(q), t64(k), t64(v), attn_mask=torch.from_numpy(mask)).numpy()
        np.testing.assert_allclose(out, want, rtol=1e-10, atol=1e-12, err_msg=f"mask shape {mask.shape}")
        blocked = ~np.broadcast_to(mask, w.shape)
        assert np.all(w[blocked] == 0.0), "blocked keys (mask False) must get weight exactly 0"
        np.testing.assert_allclose(w.sum(-1), 1.0, rtol=1e-12)


def test_sdpa_unbatched_2d_inputs():
    rng = np.random.default_rng(3)
    q, k, v = rng.normal(size=(3, 4)), rng.normal(size=(5, 4)), rng.normal(size=(5, 2))
    out, _ = m.scaled_dot_product_attention(q, k, v)
    want = F.scaled_dot_product_attention(t64(q), t64(k), t64(v)).numpy()
    np.testing.assert_allclose(out, want, rtol=1e-10, atol=1e-12)


def test_fully_masked_query_gives_zeros_not_nan():
    rng = np.random.default_rng(4)
    q, k, v = rng.normal(size=(3, 4)), rng.normal(size=(5, 4)), rng.normal(size=(5, 2))
    mask = np.ones((3, 5), dtype=bool)
    mask[1] = False  # query 1 may attend to nothing
    out, w = m.scaled_dot_product_attention(q, k, v, mask)
    assert np.all(np.isfinite(out)) and np.all(np.isfinite(w)), "a fully masked query produced nan/inf"
    np.testing.assert_allclose(w[1], 0.0)
    np.testing.assert_allclose(out[1], 0.0)
    ref_out, _ = m.scaled_dot_product_attention(q[[0, 2]], k, v)  # other rows are unaffected
    np.testing.assert_allclose(out[[0, 2]], ref_out, rtol=1e-12)


def torch_mha(x, Wq, Wk, Wv, Wo, H, mask=None):
    D = x.shape[-1]
    mha = torch.nn.MultiheadAttention(D, H, bias=False, batch_first=True, dtype=torch.float64)
    with torch.no_grad():
        mha.in_proj_weight.copy_(t64(np.concatenate([Wq.T, Wk.T, Wv.T], axis=0)))  # torch computes x @ W.T
        mha.out_proj.weight.copy_(t64(Wo.T))
    xt = t64(x)
    # nn.MultiheadAttention's boolean mask means True = BLOCKED: the opposite of our convention.
    attn_mask = None if mask is None else torch.from_numpy(~mask)
    out, _ = mha(xt, xt, xt, attn_mask=attn_mask, need_weights=False)
    return out.detach().numpy()


def test_multi_head_matches_torch():
    rng = np.random.default_rng(5)
    B, T, D, H = 2, 5, 8, 2
    x = rng.normal(size=(B, T, D))
    Wq, Wk, Wv, Wo = (rng.normal(size=(D, D)) / np.sqrt(D) for _ in range(4))
    got = m.multi_head_attention(x, Wq, Wk, Wv, Wo, H)
    assert got.shape == (B, T, D), f"output shape {got.shape}, expected {(B, T, D)}"
    np.testing.assert_allclose(got, torch_mha(x, Wq, Wk, Wv, Wo, H), rtol=1e-9, atol=1e-12)
    mask = m.causal_mask(T)
    got = m.multi_head_attention(x, Wq, Wk, Wv, Wo, 4, mask=mask)
    np.testing.assert_allclose(got, torch_mha(x, Wq, Wk, Wv, Wo, 4, mask=mask), rtol=1e-9, atol=1e-12,
                               err_msg="4 heads with a causal mask")


def test_multi_head_with_one_head_is_plain_attention():
    rng = np.random.default_rng(6)
    x = rng.normal(size=(1, 4, 6))
    Wq, Wk, Wv, Wo = (rng.normal(size=(6, 6)) for _ in range(4))
    got = m.multi_head_attention(x, Wq, Wk, Wv, Wo, 1)
    q, k, v = t64(x @ Wq), t64(x @ Wk), t64(x @ Wv)
    want = F.scaled_dot_product_attention(q, k, v).numpy() @ Wo
    np.testing.assert_allclose(got, want, rtol=1e-9, atol=1e-12)


def test_causal_output_ignores_the_future():
    rng = np.random.default_rng(7)
    B, T, D = 1, 6, 4
    x = rng.normal(size=(B, T, D))
    Ws = [rng.normal(size=(D, D)) for _ in range(4)]
    out1 = m.multi_head_attention(x, *Ws, n_heads=2, mask=m.causal_mask(T))
    x2 = x.copy()
    x2[:, 3:] = rng.normal(size=(B, T - 3, D))  # change tokens 3..5
    out2 = m.multi_head_attention(x2, *Ws, n_heads=2, mask=m.causal_mask(T))
    np.testing.assert_allclose(out2[:, :3], out1[:, :3], rtol=1e-12, err_msg="positions 0..2 must not see tokens 3..5")
