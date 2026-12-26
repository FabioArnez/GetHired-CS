import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def make(d_model=32, n_heads=4, bias=True):
    torch.manual_seed(0)
    return m.MultiHeadAttention(d_model, n_heads, bias=bias)


def reference(mha, x, context=None, mask=None):
    """nn.MultiheadAttention loaded with the same weights."""
    D = mha.q_proj.weight.shape[0]
    has_bias = mha.q_proj.bias is not None
    ref = nn.MultiheadAttention(D, mha.n_heads, bias=has_bias, batch_first=True)
    with torch.no_grad():
        ref.in_proj_weight.copy_(torch.cat([mha.q_proj.weight, mha.k_proj.weight, mha.v_proj.weight]))
        ref.out_proj.weight.copy_(mha.out_proj.weight)
        if has_bias:
            ref.in_proj_bias.copy_(torch.cat([mha.q_proj.bias, mha.k_proj.bias, mha.v_proj.bias]))
            ref.out_proj.bias.copy_(mha.out_proj.bias)
    ctx = x if context is None else context
    attn_mask = None if mask is None else ~mask  # PyTorch: True = blocked
    out, _ = ref(x, ctx, ctx, attn_mask=attn_mask, need_weights=False)
    return out


def test_parameters_and_names():
    mha = make(32, 4)
    for name in ("q_proj", "k_proj", "v_proj", "out_proj"):
        layer = getattr(mha, name)
        assert isinstance(layer, nn.Linear) and layer.weight.shape == (32, 32), name
    assert sum(p.numel() for p in mha.parameters()) == 4 * (32 * 32 + 32)
    assert sum(p.numel() for p in make(32, 4, bias=False).parameters()) == 4 * 32 * 32


def test_self_attention_matches_pytorch():
    mha = make()
    x = torch.randn(2, 5, 32)
    out = mha(x)
    assert out.shape == (2, 5, 32)
    torch.testing.assert_close(out, reference(mha, x), atol=1e-5, rtol=1e-5)


def test_cross_attention_matches_pytorch():
    mha = make()
    x, ctx = torch.randn(3, 4, 32), torch.randn(3, 7, 32)
    out = mha(x, context=ctx)
    assert out.shape == (3, 4, 32), "output length follows the queries (T), not the context (S)"
    torch.testing.assert_close(out, reference(mha, x, context=ctx), atol=1e-5, rtol=1e-5)


def test_causal_mask_matches_pytorch():
    mha = make()
    T = 6
    x = torch.randn(2, T, 32)
    causal = torch.ones(T, T, dtype=torch.bool).tril()
    torch.testing.assert_close(mha(x, mask=causal), reference(mha, x, mask=causal), atol=1e-5, rtol=1e-5)


def test_causal_mask_blocks_the_future():
    mha = make()
    T = 6
    x = torch.randn(1, T, 32)
    causal = torch.ones(T, T, dtype=torch.bool).tril()
    out1 = mha(x, mask=causal)
    x2 = x.clone()
    x2[:, -1] += 10.0  # change only the last token
    out2 = mha(x2, mask=causal)
    torch.testing.assert_close(out1[:, :-1], out2[:, :-1], msg="earlier positions must not see the last token")


@pytest.mark.parametrize("n_heads", [1, 2, 8])
def test_head_counts(n_heads):
    mha = make(32, n_heads)
    x = torch.randn(2, 3, 32)
    torch.testing.assert_close(mha(x), reference(mha, x), atol=1e-5, rtol=1e-5)


def test_gradients_flow_to_all_projections():
    mha = make()
    mha(torch.randn(2, 5, 32)).sum().backward()
    for name, p in mha.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}"


def test_rejects_indivisible_heads():
    with pytest.raises((AssertionError, ValueError)):
        m.MultiHeadAttention(30, 4)
