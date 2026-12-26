import math

import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def test_docstring_example():
    q = torch.zeros(1, 2, 4)
    k = rand(1, 3, 4)
    v = torch.arange(6.0).view(1, 3, 2)
    out, w = m.attention(q, k, v)
    torch.testing.assert_close(w, torch.full((1, 2, 3), 1 / 3), msg="zero queries must give uniform weights")
    torch.testing.assert_close(out, torch.tensor([[[2.0, 3.0], [2.0, 3.0]]]), msg="out must be the mean value row")


def test_matches_pytorch_self_attention():
    q, k, v = rand(2, 3, 5, 8, seed=1), rand(2, 3, 5, 8, seed=2), rand(2, 3, 5, 8, seed=3)
    out, w = m.attention(q, k, v)
    assert out.shape == (2, 3, 5, 8), f"out shape {tuple(out.shape)}, expected (2, 3, 5, 8)"
    assert w.shape == (2, 3, 5, 5), f"weights shape {tuple(w.shape)}, expected (B, H, T, S) = (2, 3, 5, 5)"
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v), atol=1e-5, rtol=1e-5)


def test_cross_attention_with_different_lengths_and_value_dim():
    # T = 4 queries, S = 7 keys, Dh = 6, Dv = 3: catches mixing up T/S or Dh/Dv.
    q, k, v = rand(2, 4, 6, seed=4), rand(2, 7, 6, seed=5), rand(2, 7, 3, seed=6)
    out, w = m.attention(q, k, v)
    assert out.shape == (2, 4, 3), f"out shape {tuple(out.shape)}, expected (2, T=4, Dv=3)"
    assert w.shape == (2, 4, 7), f"weights shape {tuple(w.shape)}, expected (2, T=4, S=7)"
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v), atol=1e-5, rtol=1e-5)


def test_weights_are_scaled_softmax_and_consistent_with_out():
    q, k, v = rand(3, 5, 16, seed=7), rand(3, 6, 16, seed=8), rand(3, 6, 4, seed=9)
    out, w = m.attention(q, k, v)
    expected = (q @ k.transpose(-2, -1) / math.sqrt(16)).softmax(dim=-1)
    torch.testing.assert_close(w, expected, atol=1e-6, rtol=1e-5, msg="weights != softmax(q k^T / sqrt(Dh))")
    torch.testing.assert_close(w.sum(-1), torch.ones(3, 5), msg="each query's weights must sum to 1 over the keys")
    torch.testing.assert_close(out, w @ v, atol=1e-6, rtol=1e-5, msg="out must equal weights @ v")


def test_bool_mask_true_means_attend():
    q, k, v = rand(2, 2, 4, 8, seed=10), rand(2, 2, 6, 8, seed=11), rand(2, 2, 6, 8, seed=12)
    mask = rand(4, 6, seed=13) > 0  # (T, S), broadcast over batch and heads
    mask[:, 0] = True  # keep every row non-empty for this test
    out, w = m.attention(q, k, v, mask=mask)
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v, attn_mask=mask), atol=1e-5, rtol=1e-5)
    assert torch.all(w[..., ~mask] == 0), "blocked (mask == False) positions must get exactly zero weight"


def test_key_padding_mask_broadcasts():
    q, k, v = rand(2, 3, 5, 4, seed=14), rand(2, 3, 5, 4, seed=15), rand(2, 3, 5, 4, seed=16)
    lengths = torch.tensor([5, 2])
    pad = (torch.arange(5)[None, :] < lengths[:, None])[:, None, None, :]  # (B, 1, 1, S)
    out, w = m.attention(q, k, v, mask=pad)
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v, attn_mask=pad), atol=1e-5, rtol=1e-5)
    assert torch.all(w[1, :, :, 2:] == 0), "padded keys (positions >= length) must get zero weight"


def test_is_causal_matches_pytorch():
    q, k, v = rand(2, 2, 6, 8, seed=17), rand(2, 2, 6, 8, seed=18), rand(2, 2, 6, 8, seed=19)
    out, w = m.attention(q, k, v, is_causal=True)
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v, is_causal=True), atol=1e-5, rtol=1e-5)
    upper = torch.ones(6, 6, dtype=torch.bool).triu(1)
    assert torch.all(w[..., upper] == 0), "with is_causal, query i must give zero weight to keys j > i"


def test_is_causal_combined_with_mask():
    q, k, v = rand(1, 5, 4, seed=20), rand(1, 5, 4, seed=21), rand(1, 5, 4, seed=22)
    pad = torch.tensor([True, True, True, False, True])  # (S,): key 3 is padding
    causal = torch.ones(5, 5, dtype=torch.bool).tril()
    out, _ = m.attention(q, k, v, mask=pad, is_causal=True)
    want = F.scaled_dot_product_attention(q, k, v, attn_mask=causal & pad)
    torch.testing.assert_close(out, want, atol=1e-5, rtol=1e-5, msg="mask and is_causal must be combined with AND")


def test_fully_masked_row_gives_zeros_not_nan():
    q, k, v = rand(1, 3, 4, seed=23), rand(1, 4, 4, seed=24), rand(1, 4, 2, seed=25)
    mask = torch.ones(3, 4, dtype=torch.bool)
    mask[1] = False  # query 1 may attend to nothing
    out, w = m.attention(q, k, v, mask=mask)
    assert not torch.isnan(out).any() and not torch.isnan(w).any(), "a fully masked row must not produce nan"
    assert torch.all(w[0, 1] == 0) and torch.all(out[0, 1] == 0), "a fully masked query row must give zeros"
    torch.testing.assert_close(out, F.scaled_dot_product_attention(q, k, v, attn_mask=mask), atol=1e-5, rtol=1e-5)


def test_gradients_flow():
    q, k, v = (rand(2, 4, 8, seed=s).requires_grad_() for s in (26, 27, 28))
    out, _ = m.attention(q, k, v, is_causal=True)
    out.pow(2).sum().backward()
    for name, t in (("q", q), ("k", k), ("v", v)):
        ok = t.grad is not None and torch.isfinite(t.grad).all() and t.grad.abs().sum() > 0
        assert ok, f"missing, zero or non-finite gradient for {name}"
