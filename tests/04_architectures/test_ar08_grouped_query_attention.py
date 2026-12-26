import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

D = 32


def make(n_heads=8, n_kv_heads=2, d=D, bias=False):
    torch.manual_seed(0)
    return m.GroupedQueryAttention(d, n_heads, n_kv_heads, bias=bias)


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def mha_reference(gqa, x, causal=False):
    """GQA == MHA whose K/V heads are copies: expand K/V weights head-wise with repeat_interleave, load nn.MHA."""
    H, KV = gqa.n_heads, gqa.n_kv_heads
    d, Dh, rep = x.shape[-1], gqa.q_proj.out_features // H, H // KV
    has_bias = gqa.q_proj.bias is not None

    def expand(t):  # (KV * Dh, ...) -> (H * Dh, ...): query head h gets KV head h // rep
        return t.reshape(KV, Dh, *t.shape[1:]).repeat_interleave(rep, dim=0).reshape(H * Dh, *t.shape[1:])

    ref = nn.MultiheadAttention(d, H, bias=has_bias, batch_first=True)
    with torch.no_grad():
        ref.in_proj_weight.copy_(torch.cat([gqa.q_proj.weight, expand(gqa.k_proj.weight), expand(gqa.v_proj.weight)]))
        ref.out_proj.weight.copy_(gqa.out_proj.weight)
        if has_bias:
            ref.in_proj_bias.copy_(torch.cat([gqa.q_proj.bias, expand(gqa.k_proj.bias), expand(gqa.v_proj.bias)]))
            ref.out_proj.bias.copy_(gqa.out_proj.bias)
    T = x.shape[1]
    blocked = torch.ones(T, T, dtype=torch.bool).triu(1) if causal else None  # nn.MHA: True = BLOCKED
    return ref(x, x, x, attn_mask=blocked, need_weights=False)[0]


def sdpa_gqa_reference(gqa, x, causal=False):
    """Independent reference: PyTorch's built-in GQA support in scaled_dot_product_attention."""
    B, T, _ = x.shape
    H, KV = gqa.n_heads, gqa.n_kv_heads
    Dh = gqa.q_proj.out_features // H
    q = gqa.q_proj(x).view(B, T, H, Dh).transpose(1, 2)
    k = gqa.k_proj(x).view(B, T, KV, Dh).transpose(1, 2)
    v = gqa.v_proj(x).view(B, T, KV, Dh).transpose(1, 2)
    out = F.scaled_dot_product_attention(q, k, v, is_causal=causal, enable_gqa=True)
    return gqa.out_proj(out.transpose(1, 2).reshape(B, T, H * Dh))


@pytest.mark.parametrize("H,KV", [(8, 2), (4, 4), (4, 1)])
def test_projection_shapes_and_param_count(H, KV):
    gqa = make(H, KV)
    Dh = D // H
    shapes = {"q_proj": (H * Dh, D), "k_proj": (KV * Dh, D), "v_proj": (KV * Dh, D), "out_proj": (D, H * Dh)}
    for name, shape in shapes.items():
        layer = getattr(gqa, name)
        assert isinstance(layer, nn.Linear) and layer.weight.shape == shape, f"{name}.weight must be {shape}"
        assert layer.bias is None, f"{name} must have no bias by default"
    got = sum(p.numel() for p in gqa.parameters())
    want = 2 * D * D + 2 * D * D * KV // H
    assert got == want, f"GQA(d={D}, H={H}, KV={KV}) has {got} parameters, expected 2d^2 + 2d^2*KV/H = {want}"


@pytest.mark.parametrize("causal", [False, True])
def test_equal_heads_is_standard_mha(causal):
    gqa = make(4, 4)
    x = rand(2, 6, D, seed=1)
    torch.testing.assert_close(gqa(x, causal=causal), mha_reference(gqa, x, causal), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("H,KV", [(8, 2), (4, 2), (8, 4)])
def test_gqa_matches_mha_with_shared_kv_heads(H, KV):
    gqa = make(H, KV)
    x = rand(2, 5, D, seed=2)
    out = gqa(x)
    assert out.shape == (2, 5, D)
    torch.testing.assert_close(out, mha_reference(gqa, x), atol=1e-5, rtol=1e-5,
                               msg="query head h must use KV head h // (n_heads // n_kv_heads)")
    torch.testing.assert_close(out, sdpa_gqa_reference(gqa, x), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("causal", [False, True])
def test_single_kv_head_is_multi_query_attention(causal):
    gqa = make(8, 1)
    x = rand(3, 7, D, seed=3)
    torch.testing.assert_close(gqa(x, causal=causal), mha_reference(gqa, x, causal), atol=1e-5, rtol=1e-5)


def test_causal_matches_reference_and_blocks_future():
    gqa = make(8, 2)
    x = rand(2, 6, D, seed=4)
    out = gqa(x, causal=True)
    torch.testing.assert_close(out, sdpa_gqa_reference(gqa, x, causal=True), atol=1e-5, rtol=1e-5)
    x2 = x.clone()
    x2[:, -1] += rand(D, seed=5)
    out2 = gqa(x2, causal=True)
    torch.testing.assert_close(out[:, :-1], out2[:, :-1],
                               msg="causal=True: earlier outputs changed when only the last token changed")
    assert not torch.allclose(gqa(x)[:, 0], gqa(x2)[:, 0]), "causal=False must see the future"


def test_with_bias():
    gqa = make(4, 2, bias=True)
    with torch.no_grad():
        for p in gqa.parameters():
            if p.ndim == 1:
                p.copy_(0.1 * torch.randn_like(p))
    x = rand(2, 5, D, seed=6)
    torch.testing.assert_close(gqa(x), mha_reference(gqa, x), atol=1e-5, rtol=1e-5)


def test_gradients_reach_every_projection():
    gqa = make(8, 2)
    gqa(rand(2, 5, D, seed=7), causal=True).pow(2).sum().backward()
    for name, p in gqa.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}"


@pytest.mark.parametrize("d,H,KV", [(32, 8, 3), (30, 4, 2)])
def test_rejects_invalid_head_counts(d, H, KV):
    with pytest.raises((AssertionError, ValueError)):
        m.GroupedQueryAttention(d, H, KV)
