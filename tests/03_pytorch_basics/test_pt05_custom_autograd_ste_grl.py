import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.autograd.functional import jacobian

from gymlib.loader import load_for

m = load_for(__file__)


# ---------------------------------------------------------------- A. SiLU (true gradient)


def test_silu_forward_and_backward_match_pytorch():
    x = torch.randn(5, 4, requires_grad=True)
    y = m.silu(x)
    torch.testing.assert_close(y, F.silu(x))
    w = torch.randn(5, 4)
    (g_got,) = torch.autograd.grad((y * w).sum(), x)
    (g_want,) = torch.autograd.grad((F.silu(x) * w).sum(), x)
    torch.testing.assert_close(g_got, g_want)


def test_silu_passes_gradcheck():
    x = torch.randn(6, dtype=torch.float64, requires_grad=True)
    assert torch.autograd.gradcheck(m.SiLUFunction.apply, (x,), eps=1e-6, atol=1e-5), "backward != true derivative"


def test_silu_uses_save_for_backward():
    x = torch.randn(3, requires_grad=True)
    y = m.SiLUFunction.apply(x)
    saved = y.grad_fn.saved_tensors
    assert len(saved) >= 1, "save the tensors backward needs with ctx.save_for_backward(...)"


# ---------------------------------------------------------------- B. straight-through rounding


def test_round_ste_example():
    x = torch.tensor([0.4, 1.5, 2.5, -0.6], requires_grad=True)
    y = m.round_ste(x)
    assert torch.equal(y.detach(), torch.tensor([0.0, 2.0, 2.0, -1.0])), f"got {y.tolist()}"
    y.sum().backward()
    torch.testing.assert_close(x.grad, torch.ones(4), msg="the STE passes the gradient through unchanged")


def test_round_ste_jacobian_is_identity():
    x = torch.randn(5, dtype=torch.float64) * 3
    torch.testing.assert_close(m.round_ste(x), torch.round(x))
    J = jacobian(m.round_ste, x)
    torch.testing.assert_close(J, torch.eye(5, dtype=torch.float64), msg="backward of RoundSTE must be the identity")


def test_round_ste_passes_upstream_gradient():
    x = torch.randn(3, 4, requires_grad=True)
    w = torch.randn(3, 4)
    (m.round_ste(x) * w).sum().backward()
    torch.testing.assert_close(x.grad, w)


def test_fake_quantize_example():
    got = m.fake_quantize(torch.tensor([0.12, 0.5, -3.0]), 0.1, n_bits=4)
    torch.testing.assert_close(got, torch.tensor([0.1, 0.5, -0.8]))

    x = torch.tensor([0.74, 0.76, -0.84, -0.86], requires_grad=True)  # x / 0.1 rounds to 7, 8, -8, -9
    m.fake_quantize(x, 0.1, n_bits=4).sum().backward()
    torch.testing.assert_close(
        x.grad,
        torch.tensor([1.0, 0.0, 1.0, 0.0]),
        msg="values that round to qmax=7 or qmin=-8 are in range (gradient 1); 8 and -9 are clipped (0). "
        "Did you rely on torch.clamp's gradient, which is 0 exactly at the bounds?",
    )


def test_fake_quantize_matches_pytorch_forward_and_gradient():
    for n_bits, scale in ((4, 0.125), (8, 2.0**-6), (3, 0.5)):
        qmin, qmax = -(2 ** (n_bits - 1)), 2 ** (n_bits - 1) - 1
        x = (torch.randn(200) * 2).requires_grad_(True)
        got = m.fake_quantize(x, scale, n_bits)
        want = torch.fake_quantize_per_tensor_affine(x, scale, 0, qmin, qmax)
        torch.testing.assert_close(got, want, msg=f"forward differs for n_bits={n_bits}, scale={scale}")
        w = torch.randn(200)
        (g_got,) = torch.autograd.grad((got * w).sum(), x)
        (g_want,) = torch.autograd.grad((want * w).sum(), x)
        torch.testing.assert_close(
            g_got, g_want, msg=f"gradient differs (n_bits={n_bits}): 1 inside the range, 0 where clipped"
        )
        assert (g_got == 0).any() and (g_got != 0).any(), "test data should contain clipped and unclipped values"


def test_qat_step_moves_weights():
    torch.manual_seed(0)
    layer = nn.Linear(4, 1, bias=False)
    x, y = torch.randn(16, 4), torch.randn(16, 1)
    w_q = m.fake_quantize(layer.weight, 0.05, n_bits=8)
    F.mse_loss(x @ w_q.T, y).backward()
    assert layer.weight.grad is not None and layer.weight.grad.abs().sum() > 0, (
        "with plain torch.round the weights would get zero gradient; the STE must let it through"
    )


# ---------------------------------------------------------------- C. gradient reversal


def test_grad_reverse_example():
    x = torch.tensor([1.0, -2.0], requires_grad=True)
    y = m.grad_reverse(x, 0.5)
    torch.testing.assert_close(y.detach(), torch.tensor([1.0, -2.0]), msg="forward must be the identity")
    (y * torch.tensor([3.0, 4.0])).sum().backward()
    torch.testing.assert_close(x.grad, torch.tensor([-1.5, -2.0]), msg="backward must be -lambda * grad")


def test_grad_reverse_jacobian():
    x = torch.randn(4, dtype=torch.float64)
    for lambd in (1.0, 0.3, 0.0):
        J = jacobian(lambda t: m.GradReverse.apply(t, lambd), x)
        torch.testing.assert_close(J, -lambd * torch.eye(4, dtype=torch.float64), msg=f"lambda={lambd}")


def test_grad_reverse_in_a_domain_adversarial_setup():
    torch.manual_seed(0)
    feat, label_head, domain_head = nn.Linear(6, 8), nn.Linear(8, 3), nn.Linear(8, 2)
    x = torch.randn(10, 6)
    y, d = torch.randint(0, 3, (10,)), torch.randint(0, 2, (10,))
    lambd = 0.7

    def losses(use_grl):
        f = feat(x)
        g = m.grad_reverse(f, lambd) if use_grl else f
        return F.cross_entropy(label_head(f), y), F.cross_entropy(domain_head(g), d)

    l_label, l_dom = losses(use_grl=True)
    (g_total,) = torch.autograd.grad(l_label + l_dom, feat.weight)
    l_label, l_dom = losses(use_grl=False)
    (g_label,) = torch.autograd.grad(l_label, feat.weight, retain_graph=True)
    (g_dom,) = torch.autograd.grad(l_dom, feat.weight)
    torch.testing.assert_close(
        g_total, g_label - lambd * g_dom, msg="the feature extractor must receive grad_label - lambda * grad_domain"
    )

    l_label, l_dom = losses(use_grl=True)
    (g_head_grl,) = torch.autograd.grad(l_dom, domain_head.weight)
    l_label, l_dom = losses(use_grl=False)
    (g_head,) = torch.autograd.grad(l_dom, domain_head.weight)
    torch.testing.assert_close(g_head_grl, g_head, msg="the domain head itself must get the normal gradient")
