import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def test_grad_of_examples():
    got = m.grad_of(lambda t: (t**3).sum(), torch.tensor([1.0, 2.0]))
    torch.testing.assert_close(got, torch.tensor([3.0, 12.0]))

    x = torch.randn(6)
    got = m.grad_of(lambda t: torch.logsumexp(t, 0), x)
    torch.testing.assert_close(got, x.softmax(0), msg="d logsumexp(x) / dx = softmax(x)")

    A, x = torch.randn(4, 3, dtype=torch.float64), torch.randn(3, dtype=torch.float64)
    got = m.grad_of(lambda t: (A @ t).pow(2).sum(), x)
    torch.testing.assert_close(got, 2 * A.T @ A @ x, msg="d ||Ax||^2 / dx = 2 A^T A x")


def test_grad_of_has_no_side_effects():
    x = torch.randn(3, requires_grad=True)
    got = m.grad_of(lambda t: (t * t).sum(), x)
    torch.testing.assert_close(got, 2 * x.detach())
    assert x.grad is None, "grad_of must not write x.grad: use torch.autograd.grad, not .backward()"
    assert not got.requires_grad, "return a plain tensor, without a graph attached"

    y = torch.randn(3)
    m.grad_of(lambda t: t.sin().sum(), y)
    assert not y.requires_grad, "do not call requires_grad_() on the caller's tensor"


def test_stop_gradient():
    x = torch.tensor([3.0], requires_grad=True)
    sg = m.stop_gradient(x)
    torch.testing.assert_close(sg, x.detach(), msg="stop_gradient must be the identity in the forward pass")
    assert not sg.requires_grad
    (sg * x).sum().backward()
    torch.testing.assert_close(x.grad, torch.tensor([3.0]), msg="expected d(c * x)/dx = c = 3, not 2x = 6")


def test_straight_through_one_hot():
    logits = torch.randn(4, 5, requires_grad=True)
    w = torch.randn(4, 5)
    soft = logits.softmax(-1)
    hard = F.one_hot(soft.argmax(-1), 5).float()
    out = m.straight_through(hard, soft)
    torch.testing.assert_close(out, hard, msg="the forward value must be the hard sample")
    (g_got,) = torch.autograd.grad((out * w).sum(), logits)
    (g_want,) = torch.autograd.grad((logits.softmax(-1) * w).sum(), logits)  # fresh graph
    torch.testing.assert_close(g_got, g_want, msg="the gradient must flow as if out were soft")


def test_straight_through_rounding():
    x = torch.linspace(-2, 2, 9, requires_grad=True)
    out = m.straight_through(x.round(), x)
    torch.testing.assert_close(out, x.detach().round())
    out.sum().backward()
    torch.testing.assert_close(x.grad, torch.ones(9), msg="round has zero gradient; the STE passes ones")


def test_input_saliency_linear_model():
    torch.manual_seed(0)
    model = nn.Linear(5, 3)
    x = torch.randn(4, 5)
    target = torch.tensor([0, 2, 1, 2])
    got = m.input_saliency(model, x, target)
    assert got.shape == x.shape, f"expected {tuple(x.shape)}, got {tuple(got.shape)}"
    torch.testing.assert_close(got, model.weight.detach()[target], msg="for logits = W x + b, the saliency is W[target]")
    for name, p in model.named_parameters():
        assert p.grad is None, f"{name}.grad was written: differentiate w.r.t. the input only"


def test_input_saliency_mlp_against_per_sample_loop():
    torch.manual_seed(1)
    model = nn.Sequential(nn.Linear(2 * 3 * 3, 16), nn.Tanh(), nn.Linear(16, 4))
    net = nn.Sequential(nn.Flatten(), model)  # images (B, 2, 3, 3)
    x = torch.randn(3, 2, 3, 3)
    before = x.clone()
    target = torch.tensor([3, 0, 1])
    got = m.input_saliency(net, x, target)
    for i in range(3):
        xi = x[i : i + 1].clone().requires_grad_(True)
        (gi,) = torch.autograd.grad(net(xi)[0, target[i]], xi)
        torch.testing.assert_close(got[i], gi[0], msg=f"saliency of sample {i} is wrong")
    assert torch.equal(x, before) and x.grad is None and not x.requires_grad, "x must be left untouched"
    assert all(p.grad is None for p in net.parameters()), "parameter .grad fields must stay None"


def test_second_derivative_analytic():
    x = torch.linspace(-2, 2, 7, dtype=torch.float64)
    cases = {
        "sin": (torch.sin, -torch.sin(x)),
        "x**3": (lambda t: t**3, 6 * x),
        "exp": (torch.exp, torch.exp(x)),
        "tanh": (torch.tanh, -2 * torch.tanh(x) * (1 - torch.tanh(x) ** 2)),
        "x**2": (lambda t: t**2, torch.full_like(x, 2.0)),
    }
    for name, (f, want) in cases.items():
        got = m.second_derivative(f, x)
        assert got.shape == x.shape, f"{name}: expected shape {tuple(x.shape)}"
        torch.testing.assert_close(got, want, msg=f"f = {name}: wrong second derivative")


def test_second_derivative_of_linear_function_is_zero():
    x = torch.tensor([1.0, 2.0])
    got = m.second_derivative(lambda t: 2 * t + 1, x)
    torch.testing.assert_close(got, torch.zeros(2), msg="f(x) = 2x + 1 has f'' = 0 (f' does not depend on x)")
    assert not x.requires_grad
