import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def close(got, want, what):
    torch.testing.assert_close(got, want, atol=1e-4, rtol=1e-5, msg=f"{what}: got {got}, expected {want}")


# ---------------------------------------------------------------- logsumexp


def test_logsumexp_moderate_values():
    x = torch.randn(4, 7)
    close(m.logsumexp(x, dim=-1), torch.logsumexp(x, dim=-1), "logsumexp(randn(4, 7), dim=-1)")


def test_logsumexp_other_dim_non_square():
    x = torch.randn(3, 5, 2)
    for dim in (0, 1, 2, -1):
        got, want = m.logsumexp(x, dim=dim), torch.logsumexp(x, dim=dim)
        assert got.shape == want.shape, f"dim={dim}: shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        close(got, want, f"logsumexp(x, dim={dim})")


def test_logsumexp_large_values():
    x = torch.tensor([[1000.0, 999.0, 0.0], [100.0, 100.0, 100.0]])
    close(m.logsumexp(x, dim=1), torch.logsumexp(x, dim=1), "logsumexp of large values")


def test_logsumexp_very_negative_values():
    x = torch.tensor([[-1000.0, -1001.0], [-200.0, -500.0]])
    close(m.logsumexp(x, dim=1), torch.logsumexp(x, dim=1), "logsumexp of very negative values")


def test_logsumexp_masked_rows():
    inf = float("inf")
    x = torch.tensor([[-inf, -inf, -inf], [-inf, 2.0, 500.0], [0.0, -inf, 1.0]])
    got = m.logsumexp(x, dim=1)
    want = torch.logsumexp(x, dim=1)  # [-inf, 500, log(1 + e)]
    assert got[0] == -inf, f"a fully masked row must give -inf, got {got[0]}"
    close(got[1:], want[1:], "logsumexp with some -inf entries")


# ---------------------------------------------------------------- cross-entropy


def test_cross_entropy_moderate_logits():
    logits, targets = torch.randn(6, 4), torch.tensor([0, 1, 2, 3, 1, 0])
    close(m.cross_entropy(logits, targets), F.cross_entropy(logits, targets), "cross_entropy")


def test_cross_entropy_confident_and_wrong():
    # The model is sure of class 0 but the answer is class 2: the loss is large but finite.
    logits = torch.tensor([[60.0, 0.0, -60.0], [500.0, 0.0, 0.0], [0.0, 0.0, 1000.0]])
    targets = torch.tensor([2, 1, 2])
    close(m.cross_entropy(logits, targets), F.cross_entropy(logits, targets), "confident cross_entropy")


def test_cross_entropy_gradient_at_extreme_logits():
    logits = (torch.randn(5, 3) * 80).requires_grad_()
    targets = torch.tensor([0, 1, 2, 0, 1])
    m.cross_entropy(logits, targets).backward()
    ref = logits.detach().clone().requires_grad_()
    F.cross_entropy(ref, targets).backward()
    assert torch.isfinite(logits.grad).all(), f"non-finite gradient: {logits.grad}"
    torch.testing.assert_close(logits.grad, ref.grad, atol=1e-5, rtol=1e-4)


# ---------------------------------------------------------------- binary cross-entropy


def test_bce_moderate_logits():
    z, y = torch.randn(3, 5), torch.rand(3, 5)
    close(m.bce_with_logits(z, y), F.binary_cross_entropy_with_logits(z, y), "bce_with_logits")


def test_bce_extreme_logits():
    z = torch.tensor([50.0, 50.0, -50.0, -50.0, 100.0, -100.0, 30.0, -30.0])
    y = torch.tensor([1.0, 0.0, 1.0, 0.0, 0.3, 0.7, 1.0, 0.0])
    close(m.bce_with_logits(z, y), F.binary_cross_entropy_with_logits(z, y), "bce_with_logits at |z| >= 30")


def test_bce_gradient_at_extreme_logits():
    z = torch.tensor([40.0, -40.0, 25.0, -25.0, 0.5], requires_grad=True)
    y = torch.tensor([0.0, 1.0, 1.0, 0.0, 1.0])
    m.bce_with_logits(z, y).backward()
    want = (torch.sigmoid(z.detach()) - y) / z.numel()  # d/dz of the mean BCE
    assert torch.isfinite(z.grad).all(), f"non-finite gradient: {z.grad}"
    torch.testing.assert_close(z.grad, want, atol=1e-6, rtol=1e-4)


def test_softmax_helper_is_unchanged():
    x = torch.tensor([[1000.0, 0.0, -1000.0], [1.0, 2.0, 3.0]])
    torch.testing.assert_close(m.softmax(x, dim=1), torch.softmax(x, dim=1))
