import math

import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def test_target_log_probs_example():
    got = m.target_log_probs(torch.zeros(1, 1, 4), torch.tensor([[2]]))
    torch.testing.assert_close(got, torch.tensor([[math.log(0.25)]]))


def test_target_log_probs_matches_cross_entropy():
    B, T, V = 3, 5, 11
    logits = torch.randn(B, T, V, requires_grad=True)
    targets = torch.randint(0, V, (B, T))
    got = m.target_log_probs(logits, targets)
    assert got.shape == (B, T), f"expected shape (B, T) = {(B, T)}, got {tuple(got.shape)}"
    want = -F.cross_entropy(logits.reshape(-1, V), targets.reshape(-1), reduction="none").view(B, T)
    torch.testing.assert_close(got, want)

    (g_got,) = torch.autograd.grad(got.sum(), logits)
    (g_want,) = torch.autograd.grad(want.sum(), logits)
    torch.testing.assert_close(g_got, g_want, msg="gradients w.r.t. the logits must match cross-entropy's")


def test_target_log_probs_is_stable():
    logits = torch.tensor([[[1000.0, 0.0, -1000.0]]])
    got = m.target_log_probs(logits.expand(1, 3, 3), torch.tensor([[0, 1, 2]]))
    assert torch.isfinite(got).all(), f"got {got}: use log_softmax, not log(softmax)"
    torch.testing.assert_close(got, torch.tensor([[0.0, -1000.0, -2000.0]]))


def test_bincount_example_and_dtype():
    got = m.bincount(torch.tensor([0, 2, 2, 3]), 5)
    assert got.dtype == torch.int64, f"expected int64 counts, got {got.dtype}"
    assert got.tolist() == [1, 0, 2, 1, 0], f"got {got.tolist()}, expected [1, 0, 2, 1, 0]"


@pytest.mark.parametrize("n,n_bins", [(1, 1), (50, 7), (200, 3), (5, 20)])
def test_bincount_matches_torch(n, n_bins):
    g = torch.Generator().manual_seed(n)
    idx = torch.randint(0, n_bins, (n,), generator=g)
    got = m.bincount(idx, n_bins)
    want = torch.bincount(idx, minlength=n_bins)
    assert got.tolist() == want.tolist(), f"idx={idx.tolist()}: got {got.tolist()}, expected {want.tolist()}"


def test_bincount_empty():
    got = m.bincount(torch.tensor([], dtype=torch.long), 3)
    assert got.tolist() == [0, 0, 0]


def reference_top_k(logits, k):
    vals, idx = logits.topk(k, dim=-1)
    return torch.full_like(logits, float("-inf")).scatter(-1, idx, vals)


def test_top_k_logits_example():
    got = m.top_k_logits(torch.tensor([[1.0, 5.0, 3.0, 4.0]]), 2)
    want = torch.tensor([[float("-inf"), 5.0, float("-inf"), 4.0]])
    assert torch.equal(got, want), f"got {got.tolist()}, expected {want.tolist()}"


@pytest.mark.parametrize("k", [1, 3, 7])
def test_top_k_logits_random_3d(k):
    logits = torch.randn(2, 4, 9)
    before = logits.clone()
    got = m.top_k_logits(logits, k)
    assert got.shape == logits.shape
    assert torch.equal(got, reference_top_k(logits, k)), f"k={k}: wrong entries kept"
    assert torch.equal(logits, before), "top_k_logits must not modify its input (use masked_fill, not masked_fill_)"
    probs = got.softmax(-1)
    assert ((probs > 0).sum(-1) == k).all(), "after softmax exactly k entries per row should be non-zero"


def test_top_k_logits_k_at_least_row_length():
    logits = torch.randn(3, 5)
    assert torch.equal(m.top_k_logits(logits, 5), logits)
    assert torch.equal(m.top_k_logits(logits, 50), logits)


def loop_segment_mean(values, ids, n):
    out = torch.zeros(n, values.shape[1], dtype=values.dtype)
    for s in range(n):
        rows = values[ids == s]
        if len(rows):
            out[s] = rows.mean(0)
    return out


def test_segment_mean_example():
    values = torch.tensor([[1.0, 2.0], [3.0, 4.0], [10.0, 10.0]])
    got = m.segment_mean(values, torch.tensor([0, 0, 2]), 3)
    want = torch.tensor([[2.0, 3.0], [0.0, 0.0], [10.0, 10.0]])
    assert torch.equal(got, want), f"got {got.tolist()}, expected {want.tolist()} (empty segment -> zeros)"


def test_segment_mean_random_against_loop():
    values = torch.randn(40, 6, dtype=torch.float64)
    ids = torch.randint(0, 9, (40,))
    ids[ids == 4] = 5  # make sure segment 4 is empty
    got = m.segment_mean(values, ids, 10)  # segment 9 may be empty too
    assert got.shape == (10, 6) and got.dtype == torch.float64, "expected (n_segments, D) in the input dtype"
    assert torch.isfinite(got).all(), "empty segments must give zeros, not nan"
    torch.testing.assert_close(got, loop_segment_mean(values, ids, 10))
