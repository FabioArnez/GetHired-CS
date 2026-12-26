import math

import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def check_value_and_grad(got_fn, want_fn, *inputs, msg=""):
    """Compare loss values and the gradients w.r.t. the first input."""
    x = inputs[0].detach().clone().requires_grad_(True)
    xr = inputs[0].detach().clone().requires_grad_(True)
    got, want = got_fn(x, *inputs[1:]), want_fn(xr, *inputs[1:])
    assert got.dim() == 0, f"{msg}: the loss must be a 0-dim tensor, got shape {tuple(got.shape)}"
    torch.testing.assert_close(got, want, msg=f"{msg}: loss value")
    got.backward()
    want.backward()
    torch.testing.assert_close(x.grad, xr.grad, msg=f"{msg}: gradient w.r.t. the logits")


# ---------------------------------------------------------------- cross-entropy


def test_cross_entropy_examples():
    torch.testing.assert_close(m.cross_entropy(torch.zeros(2, 4), torch.tensor([1, 3])), torch.tensor(math.log(4)))
    got = m.cross_entropy(torch.tensor([[2.0, 0.0], [0.0, 1.0]]), torch.tensor([0, -100]))
    torch.testing.assert_close(got, torch.tensor(math.log(1 + math.exp(-2))), msg="the ignored row must not count")


@pytest.mark.parametrize("smoothing", [0.0, 0.1, 0.5])
@pytest.mark.parametrize("ignore", [False, True])
def test_cross_entropy_matches_pytorch(smoothing, ignore):
    g = torch.Generator().manual_seed(0)
    logits = torch.randn(12, 7, generator=g) * 3
    target = torch.randint(0, 7, (12,), generator=g)
    kwargs = {"label_smoothing": smoothing}
    if ignore:
        target[[1, 4, 5]] = -100
    check_value_and_grad(
        lambda x, t: m.cross_entropy(x, t, **kwargs),
        lambda x, t: F.cross_entropy(x, t, **kwargs),
        logits, target, msg=f"label_smoothing={smoothing}, ignored rows={ignore}",
    )


def test_cross_entropy_custom_ignore_index_and_large_logits():
    logits = torch.tensor([[1000.0, 0.0, -1000.0], [0.0, 500.0, 0.0], [3.0, 2.0, 1.0]])
    target = torch.tensor([2, 7, 0])  # 7 is the ignore_index here
    check_value_and_grad(
        lambda x, t: m.cross_entropy(x, t, ignore_index=7, label_smoothing=0.2),
        lambda x, t: F.cross_entropy(x, t, ignore_index=7, label_smoothing=0.2),
        logits, target, msg="ignore_index=7 with extreme logits",
    )


def test_cross_entropy_all_ignored_is_nan():
    got = m.cross_entropy(torch.randn(3, 4), torch.full((3,), -100))
    assert torch.isnan(got), f"every sample ignored: PyTorch returns nan (0 / 0), got {got}"


# ---------------------------------------------------------------- BCE with logits


def test_bce_example_extreme_logits():
    got = m.bce_with_logits(torch.tensor([1e4, -1e4]), torch.tensor([1.0, 1.0]))
    torch.testing.assert_close(got, torch.tensor(5000.0), msg="naive log(sigmoid) gives inf/nan here")


def test_bce_matches_pytorch_including_extremes():
    x = torch.tensor([[-1e4, -100.0, -20.0, -1.0], [0.0, 1.5, 30.0, 1e4]])  # includes an exact 0 logit
    for y in (torch.tensor([[0.0, 1.0, 0.0, 1.0], [1.0, 0.0, 1.0, 0.0]]), torch.full((2, 4), 0.3)):
        check_value_and_grad(m.bce_with_logits, F.binary_cross_entropy_with_logits, x, y, msg=f"targets {y.tolist()}")


def test_bce_random_3d():
    g = torch.Generator().manual_seed(1)
    x = torch.randn(2, 3, 5, generator=g) * 4
    y = torch.rand(2, 3, 5, generator=g)
    check_value_and_grad(m.bce_with_logits, F.binary_cross_entropy_with_logits, x, y, msg="soft targets")


# ---------------------------------------------------------------- focal loss


def reference_focal(x, y, gamma, alpha):
    x, y = x.double(), y.double()
    p = torch.sigmoid(x)
    ce = F.binary_cross_entropy_with_logits(x, y, reduction="none")
    p_t = p * y + (1 - p) * (1 - y)
    loss = ce * (1 - p_t) ** gamma
    if alpha is not None:
        loss = (alpha * y + (1 - alpha) * (1 - y)) * loss
    return loss.mean().float()


@pytest.mark.parametrize("gamma,alpha", [(2.0, 0.25), (1.0, 0.5), (3.0, None), (2.0, 0.9)])
def test_focal_matches_reference(gamma, alpha):
    g = torch.Generator().manual_seed(2)
    x = torch.randn(64, generator=g) * 3
    y = (torch.rand(64, generator=g) < 0.3).float()
    check_value_and_grad(
        lambda a, b: m.focal_loss(a, b, gamma=gamma, alpha=alpha),
        lambda a, b: reference_focal(a, b, gamma, alpha),
        x, y, msg=f"gamma={gamma}, alpha={alpha}",
    )


def test_focal_special_cases():
    g = torch.Generator().manual_seed(3)
    x = torch.randn(30, generator=g) * 2
    y = (torch.rand(30, generator=g) < 0.5).float()
    bce = F.binary_cross_entropy_with_logits(x, y)
    torch.testing.assert_close(m.focal_loss(x, y, gamma=0.0, alpha=None), bce, msg="gamma=0, alpha=None is plain BCE")
    torch.testing.assert_close(m.focal_loss(x, y, gamma=0.0, alpha=0.5), 0.5 * bce, msg="alpha=0.5 halves every term")
    easy = m.focal_loss(torch.tensor([8.0]), torch.tensor([1.0]), gamma=2.0, alpha=None)
    assert easy < 1e-6 * F.binary_cross_entropy_with_logits(torch.tensor([8.0]), torch.tensor([1.0])), (
        "an easy, well-classified example must be strongly down-weighted"
    )


def test_focal_extreme_logits_are_finite():
    x = torch.tensor([1e4, -1e4, 50.0, -50.0], requires_grad=True)
    y = torch.tensor([1.0, 1.0, 0.0, 0.0])
    loss = m.focal_loss(x, y)
    loss.backward()
    assert torch.isfinite(loss) and torch.isfinite(x.grad).all(), f"loss {loss}, grad {x.grad}"
    want = torch.tensor((0.25 * 1e4 + 0.75 * 50.0) / 4)  # the two confidently wrong examples dominate
    torch.testing.assert_close(loss, want, msg="alpha_t = 0.25 for y=1, 0.75 for y=0; easy examples contribute ~0")


# ---------------------------------------------------------------- KL divergence


def torch_kl(p_logits, q_logits):
    return F.kl_div(F.log_softmax(q_logits, -1), F.log_softmax(p_logits, -1), reduction="batchmean", log_target=True)


def test_kl_matches_pytorch_and_gradients():
    g = torch.Generator().manual_seed(4)
    p_logits, q_logits = torch.randn(6, 5, generator=g) * 2, torch.randn(6, 5, generator=g)
    check_value_and_grad(lambda q, p: m.kl_div_logits(p, q), lambda q, p: torch_kl(p, q), q_logits, p_logits, msg="grad w.r.t. q")
    check_value_and_grad(m.kl_div_logits, torch_kl, p_logits, q_logits, msg="grad w.r.t. p")


def test_kl_properties():
    g = torch.Generator().manual_seed(5)
    a, b = torch.randn(4, 3, generator=g) * 2, torch.randn(4, 3, generator=g) * 2
    torch.testing.assert_close(m.kl_div_logits(a, a), torch.tensor(0.0), msg="KL(P || P) = 0")
    assert m.kl_div_logits(a, b) > 0, "KL is non-negative (and > 0 for different distributions)"
    assert not torch.allclose(m.kl_div_logits(a, b), m.kl_div_logits(b, a)), "KL is not symmetric"
    torch.testing.assert_close(m.kl_div_logits(a, b), torch_kl(a, b), msg="KL(P || Q) with P from the FIRST argument")
    p, q = a.softmax(-1), b.softmax(-1)
    manual = (p * (p.log() - q.log())).sum(-1).mean()
    torch.testing.assert_close(m.kl_div_logits(a, b), manual, msg="sum over classes, mean over rows")
