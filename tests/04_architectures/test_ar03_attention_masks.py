import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


# ----------------------------------------------------------------- loop references (slow but obviously right)


def loop_causal(T):
    return torch.tensor([[j <= i for j in range(T)] for i in range(T)])


def loop_window(T, w):
    return torch.tensor([[0 <= i - j < w for j in range(T)] for i in range(T)])


def loop_block(frames):
    f = frames.tolist()
    return torch.tensor([[f[j] <= f[i] for j in range(len(f))] for i in range(len(f))])


def check(got, want, what):
    assert got.dtype == torch.bool, f"{what}: dtype {got.dtype}, expected torch.bool"
    assert got.shape == want.shape, f"{what}: shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.equal(got, want), f"{what}:\n got\n{got.int()}\n expected\n{want.int()}"


# ----------------------------------------------------------------- docstring examples


def test_docstring_examples():
    check(m.causal_mask(3), torch.tensor([[1, 0, 0], [1, 1, 0], [1, 1, 1]]).bool(), "causal_mask(3)")
    check(
        m.sliding_window_mask(4, 2),
        torch.tensor([[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1]]).bool(),
        "sliding_window_mask(4, 2)",
    )
    check(
        m.padding_mask(torch.tensor([3, 1]), 4),
        torch.tensor([[1, 1, 1, 0], [1, 0, 0, 0]]).bool()[:, None, None, :],
        "padding_mask([3, 1], 4)",
    )
    check(
        m.block_causal_mask(torch.tensor([0, 0, 1, 1])),
        torch.tensor([[1, 1, 0, 0], [1, 1, 0, 0], [1, 1, 1, 1], [1, 1, 1, 1]]).bool(),
        "block_causal_mask([0, 0, 1, 1])",
    )


# ----------------------------------------------------------------- causal


@pytest.mark.parametrize("T", [1, 2, 5, 9])
def test_causal_matches_loop(T):
    check(m.causal_mask(T), loop_causal(T), f"causal_mask({T})")


# ----------------------------------------------------------------- padding


def test_padding_matches_loop_and_shape():
    lengths = torch.tensor([5, 0, 3, 1])
    T = 5
    want = torch.tensor([[j < L for j in range(T)] for L in lengths.tolist()])[:, None, None, :]
    check(m.padding_mask(lengths, T), want, f"padding_mask({lengths.tolist()}, {T})")


def test_padding_masks_keys_only_in_sdpa():
    # Changing the values/keys at padded positions must not change the outputs.
    B, H, T, Dh = 2, 2, 5, 4
    g = torch.Generator().manual_seed(0)
    q, k, v = (torch.randn(B, H, T, Dh, generator=g) for _ in range(3))
    lengths = torch.tensor([5, 3])
    pad = m.padding_mask(lengths, T)
    out1 = F.scaled_dot_product_attention(q, k, v, attn_mask=pad)
    k2, v2 = k.clone(), v.clone()
    k2[1, :, 3:] += 100.0
    v2[1, :, 3:] -= 100.0
    out2 = F.scaled_dot_product_attention(q, k2, v2, attn_mask=pad)
    torch.testing.assert_close(out1, out2, msg="padded keys (j >= length) leaked into the attention output")


# ----------------------------------------------------------------- sliding window


@pytest.mark.parametrize("T,w", [(6, 1), (6, 2), (6, 3), (7, 4), (5, 5), (4, 10)])
def test_sliding_window_matches_loop(T, w):
    check(m.sliding_window_mask(T, w), loop_window(T, w), f"sliding_window_mask({T}, {w})")


def test_sliding_window_edge_cases():
    check(m.sliding_window_mask(5, 1), torch.eye(5, dtype=torch.bool), "window=1 must be the identity")
    check(m.sliding_window_mask(5, 5), loop_causal(5), "window=T must equal the causal mask")
    got = m.sliding_window_mask(8, 3).sum(dim=1)
    want = torch.tensor([1, 2, 3, 3, 3, 3, 3, 3])
    assert torch.equal(got, want), (
        f"keys visible per query {got.tolist()}, expected {want.tolist()} (the window includes the query itself)"
    )


def test_sliding_window_rejects_bad_window():
    with pytest.raises(ValueError):
        m.sliding_window_mask(4, 0)


# ----------------------------------------------------------------- block causal


def test_block_causal_matches_loop():
    frames = torch.tensor([0, 0, 0, 1, 1, 2, 2, 2, 2])
    check(m.block_causal_mask(frames), loop_block(frames), f"block_causal_mask({frames.tolist()})")


def test_block_causal_unsorted_ids():
    frames = torch.tensor([2, 0, 1, 0, 2])
    check(m.block_causal_mask(frames), loop_block(frames), f"block_causal_mask({frames.tolist()})")


def test_block_causal_special_cases():
    check(m.block_causal_mask(torch.arange(6)), loop_causal(6), "one token per frame must equal the causal mask")
    check(
        m.block_causal_mask(torch.zeros(4, dtype=torch.long)),
        torch.ones(4, 4, dtype=torch.bool),
        "a single frame must give full (bidirectional) attention",
    )


def test_block_causal_batched():
    frames = torch.tensor([[0, 0, 1, 1, 2], [0, 1, 1, 1, 1]])
    want = torch.stack([loop_block(f) for f in frames])
    check(m.block_causal_mask(frames), want, "block_causal_mask on a (B, T) input")


# ----------------------------------------------------------------- combine


def test_combine_broadcasts_causal_and_padding():
    T = 4
    lengths = torch.tensor([4, 2, 3])
    got = m.combine(m.causal_mask(T), m.padding_mask(lengths, T))
    want = torch.zeros(3, 1, T, T, dtype=torch.bool)
    for b, L in enumerate(lengths.tolist()):
        for i in range(T):
            for j in range(T):
                want[b, 0, i, j] = j <= i and j < L
    check(got, want, "combine(causal, padding)")


def test_combine_three_masks_and_single_mask():
    T = 6
    a, b = loop_causal(T), loop_window(T, 3)
    c = torch.tensor([True, False, True, True, True, True])  # (T,) broadcast over rows
    check(m.combine(a, b, c), a & b & c, "combine of three masks")
    check(m.combine(b), b, "combine of a single mask must return it unchanged")


def test_combine_with_no_masks_raises():
    with pytest.raises(ValueError):
        m.combine()
