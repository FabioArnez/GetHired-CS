import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

D, H = 32, 4


def make_block(causal=False, d=D, h=H, mlp_ratio=4):
    torch.manual_seed(0)
    blk = m.Block(d, h, mlp_ratio=mlp_ratio, causal=causal)
    # Random LayerNorm affine parameters, so that swapping ln1/ln2 or skipping them is detected.
    with torch.no_grad():
        for ln in (blk.ln1, blk.ln2):
            ln.weight.copy_(1 + 0.3 * torch.randn_like(ln.weight))
            ln.bias.copy_(0.3 * torch.randn_like(ln.bias))
    return blk


def reference_block(blk, x, causal):
    """The same block assembled from nn.LayerNorm + nn.MultiheadAttention + nn.Linear, weights copied."""
    d = x.shape[-1]
    ln1, ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
    mha = nn.MultiheadAttention(d, blk.attn.n_heads, batch_first=True)
    hidden = blk.mlp.fc1.out_features
    fc1, fc2 = nn.Linear(d, hidden), nn.Linear(hidden, d)
    with torch.no_grad():
        ln1.load_state_dict(blk.ln1.state_dict())
        ln2.load_state_dict(blk.ln2.state_dict())
        mha.in_proj_weight.copy_(blk.attn.qkv.weight)  # same [W_q; W_k; W_v] layout
        mha.in_proj_bias.copy_(blk.attn.qkv.bias)
        mha.out_proj.weight.copy_(blk.attn.out_proj.weight)
        mha.out_proj.bias.copy_(blk.attn.out_proj.bias)
        fc1.load_state_dict(blk.mlp.fc1.state_dict())
        fc2.load_state_dict(blk.mlp.fc2.state_dict())
    T = x.shape[1]
    blocked = torch.ones(T, T, dtype=torch.bool).triu(1) if causal else None  # nn.MHA: True = BLOCKED
    h = ln1(x)
    x = x + mha(h, h, h, attn_mask=blocked, need_weights=False)[0]
    x = x + fc2(F.gelu(fc1(ln2(x))))
    return x


def test_attribute_names_and_shapes():
    blk = make_block()
    assert isinstance(blk.ln1, nn.LayerNorm) and isinstance(blk.ln2, nn.LayerNorm)
    assert isinstance(blk.attn.qkv, nn.Linear) and blk.attn.qkv.weight.shape == (3 * D, D), "attn.qkv: (3D, D)"
    assert isinstance(blk.attn.out_proj, nn.Linear) and blk.attn.out_proj.weight.shape == (D, D)
    assert blk.mlp.fc1.weight.shape == (4 * D, D), f"mlp.fc1 weight {tuple(blk.mlp.fc1.weight.shape)}, expected (4D, D)"
    assert blk.mlp.fc2.weight.shape == (D, 4 * D), f"mlp.fc2 weight {tuple(blk.mlp.fc2.weight.shape)}, expected (D, 4D)"


@pytest.mark.parametrize("d,mlp_ratio", [(32, 4), (16, 4), (24, 2)])
def test_parameter_count(d, mlp_ratio):
    blk = m.Block(d, 4, mlp_ratio=mlp_ratio)
    got = sum(p.numel() for p in blk.parameters())
    hid = mlp_ratio * d
    want = (3 * d * d + 3 * d) + (d * d + d) + (d * hid + hid) + (hid * d + d) + 4 * d
    assert got == want, f"Block({d}, 4, mlp_ratio={mlp_ratio}) has {got} parameters, expected {want}"
    if mlp_ratio == 4:
        assert got == 12 * d * d + 13 * d


def test_output_shape():
    blk = make_block()
    x = torch.randn(3, 7, D)
    assert blk(x).shape == (3, 7, D)
    assert blk.attn(x).shape == (3, 7, D) and blk.mlp(x).shape == (3, 7, D)


def test_zeroed_output_projections_make_the_block_the_identity():
    # With pre-LN wiring, x + 0 + 0 = x exactly. Post-LN (LN after the residual add) would not be the identity.
    blk = make_block()
    with torch.no_grad():
        for layer in (blk.attn.out_proj, blk.mlp.fc2):
            layer.weight.zero_()
            layer.bias.zero_()
    x = 5 * torch.randn(2, 6, D) + 3  # far from zero-mean / unit-variance on purpose
    torch.testing.assert_close(blk(x), x, msg="residual wiring: with zero branch outputs the block must return x")


def test_attention_branch_alone():
    # Zero only the MLP output: the block must be x + attn(ln1(x)).
    blk = make_block(causal=False)
    with torch.no_grad():
        blk.mlp.fc2.weight.zero_()
        blk.mlp.fc2.bias.zero_()
    x = torch.randn(2, 5, D)
    torch.testing.assert_close(blk(x), x + blk.attn(blk.ln1(x)), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("causal", [False, True])
def test_matches_pytorch_reference(causal):
    blk = make_block(causal=causal)
    x = torch.randn(2, 6, D)
    torch.testing.assert_close(blk(x), reference_block(blk, x, causal), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("n_heads", [1, 2, 8])
def test_head_counts_match_reference(n_heads):
    blk = make_block(h=n_heads)
    x = torch.randn(2, 5, D)
    torch.testing.assert_close(blk(x), reference_block(blk, x, False), atol=1e-5, rtol=1e-5)


def test_causal_block_ignores_the_future():
    blk = make_block(causal=True)
    x = torch.randn(1, 6, D)
    x2 = x.clone()
    x2[:, 4:] += torch.randn(1, 2, D)  # change positions 4 and 5 only (not by a constant: LN would remove it)
    y1, y2 = blk(x), blk(x2)
    torch.testing.assert_close(y1[:, :4], y2[:, :4], msg="causal block: outputs before position 4 changed")
    assert not torch.allclose(y1[:, 4:], y2[:, 4:])


def test_non_causal_block_sees_the_future():
    blk = make_block(causal=False)
    x = torch.randn(1, 6, D)
    x2 = x.clone()
    x2[:, -1] += torch.randn(D)  # a random change (a constant shift would be removed by LayerNorm)
    assert not torch.allclose(blk(x)[:, 0], blk(x2)[:, 0]), "causal=False must be bidirectional"


def test_gradients_reach_every_parameter():
    blk = make_block(causal=True)
    blk(torch.randn(2, 5, D)).pow(2).sum().backward()
    for name, p in blk.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}"


def test_rejects_indivisible_heads():
    with pytest.raises((AssertionError, ValueError)):
        m.Block(30, 4)
