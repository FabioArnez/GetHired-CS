import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(x, floor, grad):
    x = x.clone().requires_grad_()
    label = f"x = {[round(v, 4) for v in x.flatten().tolist()]} of shape {tuple(x.shape)}, floor = {floor}"
    y = m.limited_sqrt(x, floor)
    assert y.shape == x.shape, f"{label}: the result has shape {tuple(y.shape)}"
    want_y = torch.tensor([math.sqrt(v) for v in x.flatten().tolist()], dtype=x.dtype).reshape(x.shape)
    assert torch.allclose(y, want_y), f"{label}: returned {y.tolist()}, expected {want_y.tolist()}"
    y.backward(grad)
    slopes = [1 / (2 * max(math.sqrt(v), floor)) for v in x.flatten().tolist()]
    want = grad * torch.tensor(slopes, dtype=x.dtype).reshape(x.shape)
    assert x.grad.shape == x.shape, f"{label}: the gradient has shape {tuple(x.grad.shape)}"
    assert torch.allclose(x.grad, want), f"{label}, incoming gradient {grad.tolist()}: x.grad is {x.grad.tolist()}, expected {want.tolist()}"


def test_example():
    check(torch.tensor([4.0, 0.25, 0.0]), 0.25, torch.ones(3))


def test_incoming_gradient_is_used():
    check(torch.tensor([4.0, 0.25, 0.0]), 0.25, torch.tensor([3.0, -2.0, 10.0]))


def test_random_shapes():
    g = torch.Generator().manual_seed(0)
    for shape in [(1,), (5,), (2, 3), (4, 1, 3)]:
        for floor in (0.01, 0.5, 2.0):
            x = 3 * torch.rand(shape, generator=g, dtype=torch.float64)
            check(x, floor, torch.randn(shape, generator=g, dtype=torch.float64))


def test_length_of_a_zero_vector():
    v = torch.zeros(3, requires_grad=True)
    m.limited_sqrt((v**2).sum(), 0.25).backward()
    assert v.grad.tolist() == [0.0, 0.0, 0.0], f"the gradient of the length of a zero vector is {v.grad.tolist()}, expected zeros"


def test_true_gradient_above_the_floor():
    x = torch.tensor([0.5, 1.0, 2.0, 9.0], dtype=torch.float64, requires_grad=True)
    assert torch.autograd.gradcheck(lambda t: m.limited_sqrt(t, 0.1), (x,)), "gradcheck failed where the root is above the floor"
