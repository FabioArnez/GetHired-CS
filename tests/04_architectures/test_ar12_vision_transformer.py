import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def small_vit(**kw):
    torch.manual_seed(0)
    cfg = dict(img_size=16, patch_size=4, in_chans=3, n_classes=4, d_model=32, depth=2, n_heads=4)
    cfg.update(kw)
    return m.ViT(**cfg)


def loop_patch_reference(x, conv):
    """Explicit loop over the patch grid, row-major: one dot product per patch and filter."""
    P = conv.kernel_size[0]
    B, C, H, W = x.shape
    tokens = []
    for i in range(H // P):
        for j in range(W // P):
            patch = x[:, :, i * P : (i + 1) * P, j * P : (j + 1) * P]  # (B, C, P, P)
            tokens.append(torch.einsum("bcij,dcij->bd", patch, conv.weight) + conv.bias)
    return torch.stack(tokens, dim=1)  # (B, N, D)


# ----------------------------------------------------------------------------- patch embedding


def test_patch_embed_shape_and_conv():
    pe = m.PatchEmbed(4, 3, 16)
    assert isinstance(pe.proj, nn.Conv2d), "proj must be an nn.Conv2d"
    assert pe.proj.kernel_size == (4, 4) and pe.proj.stride == (4, 4), "kernel_size and stride must equal the patch size"
    out = pe(torch.randn(2, 3, 8, 12))
    assert out.shape == (2, 6, 16), f"(2, 3, 8, 12) with P=4 -> 2 x 3 = 6 patches; got {tuple(out.shape)}"


def test_patch_embed_matches_explicit_patch_loop():
    torch.manual_seed(0)
    pe = m.PatchEmbed(4, 3, 16)
    x = torch.randn(2, 3, 8, 12)  # non-square: catches column-major patch order
    torch.testing.assert_close(pe(x), loop_patch_reference(x, pe.proj), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("shape, P", [((2, 3, 8, 12), 4), ((1, 1, 6, 6), 3), ((2, 2, 8, 8), 2)])
def test_unfold_linear_equals_conv(shape, P):
    torch.manual_seed(1)
    conv = nn.Conv2d(shape[1], 5, kernel_size=P, stride=P)
    x = torch.randn(*shape)
    want = F.conv2d(x, conv.weight, conv.bias, stride=P).flatten(2).transpose(1, 2)
    got = m.patch_embed_via_unfold(x, conv)
    assert got.shape == want.shape, f"got {tuple(got.shape)}, expected {tuple(want.shape)}"
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-5)


def test_unfold_linear_equals_patch_embed_module():
    torch.manual_seed(2)
    pe = m.PatchEmbed(4, 3, 16)
    x = torch.randn(3, 3, 16, 16)
    torch.testing.assert_close(m.patch_embed_via_unfold(x, pe.proj), pe(x), atol=1e-5, rtol=1e-5)


def test_unfold_does_not_call_conv(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("patch_embed_via_unfold must not use a convolution")

    monkeypatch.setattr(F, "conv2d", forbidden)
    monkeypatch.setattr(nn.Conv2d, "forward", forbidden)
    conv = nn.Conv2d(3, 4, kernel_size=2, stride=2)
    assert m.patch_embed_via_unfold(torch.randn(1, 3, 4, 4), conv).shape == (1, 4, 4)


# ----------------------------------------------------------------------------- the model


def test_parameters_and_shapes():
    vit = small_vit()
    assert vit.cls_token.shape == (1, 1, 32)
    assert vit.pos_embed.shape == (1, 17, 32), "pos_embed needs N + 1 = 16 + 1 rows (one for CLS)"
    assert isinstance(vit.head, nn.Linear) and isinstance(vit.norm, nn.LayerNorm)
    assert len(vit.blocks) == 2
    assert vit.pos_embed.abs().sum() > 0, "pos_embed should be randomly initialised, not zeros"
    x = torch.randn(5, 3, 16, 16)
    assert vit(x).shape == (5, 4)


@pytest.mark.parametrize("img, patch, n_tokens", [(32, 8, 17), (32, 4, 65), (24, 8, 10), (16, 16, 2)])
def test_number_of_tokens(img, patch, n_tokens):
    vit = m.ViT(img_size=img, patch_size=patch, d_model=16, depth=1, n_heads=2)
    feats = vit.forward_features(torch.randn(2, 3, img, img))
    assert feats.shape == (2, n_tokens, 16), (
        f"img {img}, patch {patch}: expected (H/P)*(W/P) + 1 = {n_tokens} tokens, got {feats.shape[1]}"
    )


def test_head_reads_the_normalised_cls_token():
    vit = small_vit().eval()
    x = torch.randn(3, 3, 16, 16)
    feats = vit.forward_features(x)
    torch.testing.assert_close(vit(x), vit.head(feats[:, 0]), msg="forward must be head(forward_features(x)[:, 0])")
    # final LayerNorm (default affine = identity at init): every token has mean 0, variance 1
    torch.testing.assert_close(feats.mean(-1), torch.zeros(3, 17), atol=1e-5, rtol=0)
    torch.testing.assert_close(feats.var(-1, unbiased=False), torch.ones(3, 17), atol=1e-3, rtol=0)


def swap_patches(x, P, a, b):
    """Swap the P x P patch at grid position a=(i, j) with the one at b."""
    x = x.clone()
    (i1, j1), (i2, j2) = a, b
    pa = x[:, :, i1 * P : (i1 + 1) * P, j1 * P : (j1 + 1) * P].clone()
    x[:, :, i1 * P : (i1 + 1) * P, j1 * P : (j1 + 1) * P] = x[:, :, i2 * P : (i2 + 1) * P, j2 * P : (j2 + 1) * P]
    x[:, :, i2 * P : (i2 + 1) * P, j2 * P : (j2 + 1) * P] = pa
    return x


@torch.no_grad()
def test_position_embedding_is_what_breaks_permutation_invariance():
    vit = small_vit().eval()
    x = torch.randn(2, 3, 16, 16)
    x_swapped = swap_patches(x, 4, (0, 0), (2, 3))
    vit.pos_embed.normal_(0.0, 1.0)
    assert not torch.allclose(vit(x), vit(x_swapped), atol=1e-4), (
        "swapping two patches did not change the output: is pos_embed added to the tokens?"
    )
    vit.pos_embed.zero_()  # without positions, attention cannot tell where a patch came from
    torch.testing.assert_close(vit(x), vit(x_swapped), atol=1e-4, rtol=1e-4)


def test_gradients_reach_every_parameter():
    vit = small_vit()
    F.cross_entropy(vit(torch.randn(4, 3, 16, 16)), torch.tensor([0, 1, 2, 3])).backward()
    for name, p in vit.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}"


def test_overfits_a_tiny_batch():
    vit = small_vit()
    g = torch.Generator().manual_seed(0)
    x = torch.randn(8, 3, 16, 16, generator=g)
    y = torch.tensor([0, 1, 2, 3, 0, 1, 2, 3])
    opt = torch.optim.Adam(vit.parameters(), lr=3e-3)
    for _ in range(80):
        loss = F.cross_entropy(vit(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    vit.eval()
    with torch.no_grad():
        logits = vit(x)
    acc = (logits.argmax(-1) == y).float().mean().item()
    final = F.cross_entropy(logits, y).item()
    assert acc == 1.0 and final < 0.1, f"could not memorise 8 images: accuracy {acc:.2f}, loss {final:.3f}"
