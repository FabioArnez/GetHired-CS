import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def loop_split_heads(x, H):
    B, T, D = x.shape
    Dh = D // H
    out = torch.empty(B, H, T, Dh, dtype=x.dtype)
    for b in range(B):
        for h in range(H):
            for t in range(T):
                for d in range(Dh):
                    out[b, h, t, d] = x[b, t, h * Dh + d]
    return out


def loop_patchify(x, P):
    B, C, H, W = x.shape
    h, w = H // P, W // P
    out = torch.empty(B, h * w, P * P * C, dtype=x.dtype)
    for b in range(B):
        for r in range(h):
            for c in range(w):
                for i in range(P):
                    for j in range(P):
                        for ch in range(C):
                            out[b, r * w + c, (i * P + j) * C + ch] = x[b, ch, r * P + i, c * P + j]
    return out


def test_split_heads_shape_and_placement():
    x = torch.randn(2, 5, 12)
    got = m.split_heads(x, 3)
    assert got.shape == (2, 3, 5, 4), f"expected (B, H, T, Dh) = (2, 3, 5, 4), got {tuple(got.shape)}"
    assert torch.equal(got, loop_split_heads(x, 3)), "out[b, h, t, d] must equal x[b, t, h*Dh + d]"


def test_split_heads_rejects_indivisible():
    with pytest.raises((ValueError, AssertionError)):
        m.split_heads(torch.randn(1, 2, 10), 3)


def test_merge_heads_inverts_split_heads():
    x = torch.randn(3, 7, 16)
    for H in (1, 2, 4, 16):
        back = m.merge_heads(m.split_heads(x, H))
        assert back.shape == x.shape, f"H={H}: expected {tuple(x.shape)}, got {tuple(back.shape)}"
        assert torch.equal(back, x), f"H={H}: merge_heads(split_heads(x)) must give back x exactly"


def test_merge_heads_placement():
    x = torch.randn(2, 3, 4, 5)  # (B, H, T, Dh), contiguous
    got = m.merge_heads(x)
    want = torch.cat([x[:, h] for h in range(3)], dim=-1)  # (B, T, H*Dh), head-major channels
    assert got.shape == (2, 4, 15)
    assert torch.equal(got, want), "out[b, t, h*Dh + d] must equal x[b, h, t, d]"


def test_patchify_docstring_examples():
    x = torch.arange(16).view(1, 1, 4, 4)
    want = torch.tensor([[[0, 1, 4, 5], [2, 3, 6, 7], [8, 9, 12, 13], [10, 11, 14, 15]]])
    got = m.patchify(x, 2)
    assert torch.equal(got, want), f"got {got.tolist()}, expected {want.tolist()}"

    x = torch.arange(8).view(1, 2, 2, 2)
    got = m.patchify(x, 2)
    want = torch.tensor([[[0, 4, 1, 5, 2, 6, 3, 7]]])
    assert torch.equal(got, want), f"channel-last order inside a patch: got {got.tolist()}, expected {want.tolist()}"


@pytest.mark.parametrize("shape,P", [((2, 3, 4, 6), 2), ((1, 2, 6, 6), 3), ((2, 1, 4, 4), 4), ((1, 3, 5, 5), 1)])
def test_patchify_matches_loop_reference(shape, P):
    x = torch.randn(*shape)
    got = m.patchify(x, P)
    want = loop_patchify(x, P)
    assert got.shape == want.shape, f"expected {tuple(want.shape)}, got {tuple(got.shape)}"
    assert torch.equal(got, want), f"shape={shape}, P={P}: some element is in the wrong place"


def test_patchify_matches_unfold_reordered():
    B, C, H, W, P = 2, 3, 8, 12, 4
    x = torch.randn(B, C, H, W)
    cols = F.unfold(x, kernel_size=P, stride=P)  # (B, C*P*P, N), features in (ch, i, j) order
    N = cols.shape[-1]
    want = cols.view(B, C, P * P, N).permute(0, 3, 2, 1).reshape(B, N, P * P * C)
    assert torch.equal(m.patchify(x, P), want)


def test_patchify_rejects_indivisible():
    # (NotImplementedError is a RuntimeError, so only ValueError / AssertionError count here)
    with pytest.raises((ValueError, AssertionError)):
        m.patchify(torch.randn(1, 3, 5, 6), 2)


def test_unpatchify_round_trips():
    x = torch.randn(2, 3, 8, 12)
    for P in (1, 2, 4):
        patches = m.patchify(x, P)
        back = m.unpatchify(patches, P, 8, 12)
        assert back.shape == x.shape, f"P={P}: expected {tuple(x.shape)}, got {tuple(back.shape)}"
        assert torch.equal(back, x), f"P={P}: unpatchify(patchify(x)) must give back x exactly"

    tokens = torch.randn(2, 6, 4 * 3)  # 2x3 grid of 2x2 patches, C = 3
    img = m.unpatchify(tokens, 2, 4, 6)
    assert img.shape == (2, 3, 4, 6)
    assert torch.equal(m.patchify(img, 2), tokens), "patchify(unpatchify(t)) must give back t exactly"


def test_unpatchify_placement():
    tokens = torch.randn(1, 4, 2 * 2 * 3)  # 2x2 grid, P = 2, C = 3
    img = m.unpatchify(tokens, 2, 4, 4)
    for r in range(2):
        for c in range(2):
            for i in range(2):
                for j in range(2):
                    for ch in range(3):
                        want = tokens[0, r * 2 + c, (i * 2 + j) * 3 + ch]
                        got = img[0, ch, r * 2 + i, c * 2 + j]
                        assert got == want, f"pixel (ch={ch}, y={r * 2 + i}, x={c * 2 + j}) is wrong"
