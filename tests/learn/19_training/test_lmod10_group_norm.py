import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def check(x, groups, **more):
    before = x.detach().clone()
    got = m.group_norm(x, groups, **more)
    want = F.group_norm(before, groups, **more)
    label = f"x of shape {tuple(x.shape)}, groups={groups}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, rtol=1e-6, atol=1e-6), f"{label}: returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(x, before), f"{label}: the input was changed"
    return got


def randn(*shape, seed=0):
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)


def test_example():
    x = torch.tensor([[[1.0, 3.0], [5.0, 7.0], [0.0, 0.0], [2.0, 2.0]]], dtype=torch.float64)
    got = check(x, 2)
    want = torch.tensor([[[-1.342, -0.447], [0.447, 1.342], [-1.0, -1.0], [1.0, 1.0]]], dtype=torch.float64)
    assert torch.allclose(got, want, atol=1e-3), f"the example gave {got.tolist()}, expected {want.tolist()}"


def test_every_number_of_groups():
    x = 3 * randn(2, 6, 5) + 4
    for groups in (1, 2, 3, 6):
        check(x, groups)


def test_channels_differ_in_size():
    # channel c is about 10**c, so a group made of the wrong channels shows at once
    x = randn(3, 4, 5, seed=1) + 10.0 ** torch.arange(4, dtype=torch.float64)[:, None]
    check(x, 2)


def test_examples_do_not_influence_each_other():
    x = randn(4, 6, 3, seed=2)
    whole = check(x, 3)
    alone = m.group_norm(x[1:2], 3)
    assert torch.allclose(whole[1:2], alone), "example 1 is normalised differently when it is alone in the batch"


def test_eps_inside_the_square_root():
    check(0.01 * randn(2, 4, 3, seed=3), 2, eps=1e-2)


def test_constant_group_becomes_zeros():
    x = randn(1, 4, 3, seed=4)
    x[0, :2] = 5.0
    got = check(x, 2)
    assert torch.equal(got[0, :2], torch.zeros(2, 3, dtype=torch.float64)), f"a constant group gave {got[0, :2].tolist()}, expected zeros"


def test_transposed_input():
    x = randn(2, 5, 6, seed=5).transpose(1, 2)  # (batch, length, channels) turned into (batch, channels, length)
    check(x, 3)


def test_gradient():
    x = randn(2, 4, 3, seed=6).requires_grad_()
    y = randn(2, 4, 3, seed=7)
    (grad,) = torch.autograd.grad((m.group_norm(x, 2) * y).sum(), x)
    (want,) = torch.autograd.grad((F.group_norm(x, 2) * y).sum(), x)
    assert torch.allclose(grad, want, atol=1e-6), f"the gradient is {grad.tolist()}, expected {want.tolist()}"
