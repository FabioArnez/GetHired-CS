import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

D, NH, C = 16, 4, 6


def make():
    torch.manual_seed(0)
    return m.AdaLNZeroBlock(D, NH, C)


def randomize_modulation(block, std=0.5, seed=1):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        block.modulation.weight.copy_(std * torch.randn(block.modulation.weight.shape, generator=g))
        block.modulation.bias.copy_(std * torch.randn(block.modulation.bias.shape, generator=g))


def reference(block, x, c):
    """The DiT block written out with F.* and the block's own attention / MLP modules."""
    mods = F.linear(F.silu(c), block.modulation.weight, block.modulation.bias)
    s1, sc1, g1, s2, sc2, g2 = (u[:, None, :] for u in mods.chunk(6, dim=-1))
    h = F.layer_norm(x, (D,), eps=1e-6) * (1 + sc1) + s1
    x = x + g1 * block.attn(h, h, h, need_weights=False)[0]
    h = F.layer_norm(x, (D,), eps=1e-6) * (1 + sc2) + s2
    return x + g2 * block.mlp(h)


def test_modulate():
    h = torch.randn(3, 5, D)
    shift, scale = torch.randn(3, D), torch.randn(3, D)
    torch.testing.assert_close(m.modulate(h, shift, scale), h * (1 + scale[:, None]) + shift[:, None])
    torch.testing.assert_close(m.modulate(h, torch.zeros(3, D), torch.zeros(3, D)), h,
                               msg="zero shift and scale must leave h unchanged (1 + scale)")


def test_structure():
    block = make()
    for name in ("norm1", "norm2"):
        norm = getattr(block, name)
        assert isinstance(norm, nn.LayerNorm) and norm.weight is None and norm.bias is None, (
            f"{name} must be a LayerNorm WITHOUT learnable affine (elementwise_affine=False)"
        )
    assert isinstance(block.attn, nn.MultiheadAttention) and block.attn.batch_first
    assert isinstance(block.modulation, nn.Linear) and block.modulation.weight.shape == (6 * D, C)
    assert torch.count_nonzero(block.modulation.weight) == 0 and torch.count_nonzero(block.modulation.bias) == 0, (
        "the modulation Linear must be zero-initialized (weight and bias)"
    )
    assert isinstance(block.mlp[0], nn.Linear) and block.mlp[0].out_features == 4 * D


def test_identity_at_init():
    block = make()
    x, c = torch.randn(2, 5, D), torch.randn(2, C)
    out = block(x, c)
    assert out.shape == x.shape
    torch.testing.assert_close(out, x, atol=0, rtol=0, msg="with all gates at 0 the block must return x exactly")


def test_gradients_at_init_reach_the_modulation_only():
    block = make()
    x, c = torch.randn(2, 5, D), torch.randn(2, C)
    target = torch.randn(2, 5, D)
    (block(x, c) * target).sum().backward()
    assert block.modulation.weight.grad is not None and block.modulation.weight.grad.abs().sum() > 0, (
        "the zero-initialized modulation must still receive a gradient (d out / d gate = branch output)"
    )
    for name, p in list(block.attn.named_parameters()) + list(block.mlp.named_parameters()):
        assert p.grad is None or p.grad.abs().sum() == 0, (
            f"{name}: attention / MLP weights should get zero gradient at init (their output is multiplied by gate 0)"
        )


def test_matches_reference_after_randomizing_the_modulation():
    block = make()
    randomize_modulation(block)
    x, c = torch.randn(3, 4, D), torch.randn(3, C)
    torch.testing.assert_close(block(x, c), reference(block, x, c), atol=1e-4, rtol=1e-4)


def test_chunk_order_gate1_is_the_third_chunk():
    block = make()
    with torch.no_grad():
        block.modulation.bias[2 * D : 3 * D] = 1.0  # gate1 = 1, every other chunk stays 0
    x, c = torch.randn(2, 5, D), torch.randn(2, C)
    h = F.layer_norm(x, (D,), eps=1e-6)
    want = x + block.attn(h, h, h, need_weights=False)[0]
    torch.testing.assert_close(block(x, c), want, atol=1e-4, rtol=1e-4,
                               msg="chunks must be ordered (shift1, scale1, gate1, shift2, scale2, gate2)")


def test_conditioning_is_per_sample():
    block = make()
    randomize_modulation(block)
    x = torch.randn(1, 5, D).expand(2, 5, D).contiguous()  # the same tokens twice
    c = torch.randn(2, C)
    out = block(x, c)
    assert not torch.allclose(out[0], out[1], atol=1e-4), "different conditions must give different outputs"
    same = block(x, c[:1].expand(2, C))
    torch.testing.assert_close(same[0], same[1], msg="same tokens and same condition must give the same output")
