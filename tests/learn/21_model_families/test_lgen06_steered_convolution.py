import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def make(inputs=3, channels=4, kernel=2, cond_dim=5, seed=0, bias=True):
    torch.manual_seed(seed)
    conv = nn.Conv1d(inputs, channels, kernel, bias=bias)
    old = nn.Conv1d(inputs, channels, kernel, bias=bias)
    old.load_state_dict(conv.state_dict())  # a copy that nobody trains
    return old, m.SteeredConv(conv, cond_dim)


def train(layer, x, cond, steps=10):
    """A few steps with everything that can be trained; returns the first gradients of the two dials."""
    trained = [p for p in layer.parameters() if p.requires_grad]
    assert trained, "no parameter of the layer requires a gradient, so nothing can be trained"
    opt = torch.optim.Adam(trained, lr=0.05)
    first = None
    for _ in range(steps):
        opt.zero_grad()
        ((layer(x, cond) - 1.0) ** 2).mean().backward()
        if first is None:
            first = [p.weight.grad for p in (layer.to_scale, layer.to_shift)]
            first = [None if g is None else g.clone() for g in first]
        opt.step()
    return first


def test_unchanged_at_the_start():
    for inputs, channels, kernel, cond_dim, batch, time in ((3, 4, 2, 5, 2, 9), (1, 6, 3, 2, 5, 7), (2, 3, 1, 4, 3, 3)):
        old, layer = make(inputs, channels, kernel, cond_dim)
        x, cond = torch.randn(batch, inputs, time), torch.randn(batch, cond_dim)
        got, want = layer(x, cond), old(x)
        label = f"x of shape {tuple(x.shape)}, cond of shape {tuple(cond.shape)}, {channels} channels"
        assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        assert torch.equal(got, want), f"{label}: a new layer must return exactly conv(x); it is off by up to {(got - want).abs().max().item():.3f}"


def test_against_loops():
    for inputs, channels, kernel, cond_dim, batch, time in ((3, 4, 2, 5, 2, 9), (1, 6, 3, 2, 5, 7), (2, 3, 1, 4, 3, 3)):
        old, layer = make(inputs, channels, kernel, cond_dim, seed=1)
        a, b = torch.randn(channels, cond_dim), torch.randn(channels, cond_dim)
        with torch.no_grad():
            layer.to_scale.weight.copy_(a)
            layer.to_shift.weight.copy_(b)
        x, cond = torch.randn(batch, inputs, time), torch.randn(batch, cond_dim)
        y = old(x).detach()
        want = torch.empty_like(y)
        for i in range(batch):
            for c in range(channels):
                scale = sum(a[c, k] * cond[i, k] for k in range(cond_dim))
                shift = sum(b[c, k] * cond[i, k] for k in range(cond_dim))
                want[i, c] = y[i, c] * (1 + scale) + shift
        got = layer(x, cond)
        label = f"x of shape {tuple(x.shape)}, cond of shape {tuple(cond.shape)}, {channels} channels"
        assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        assert torch.allclose(got, want, atol=1e-4), f"{label}: example 0 is\n{got[0].tolist()}\nexpected\n{want[0].tolist()}"


def test_only_the_dials_are_trained():
    for bias in (True, False):
        old, layer = make(bias=bias)
        names = sorted(name for name, p in layer.named_parameters() if p.requires_grad)
        assert names == ["to_scale.weight", "to_shift.weight"], f"the trained parameters are {names}, expected the weights of to_scale and to_shift"
        train(layer, torch.randn(6, 3, 9), torch.randn(6, 5))
        for name, p in layer.conv.named_parameters():
            assert torch.equal(p, old.state_dict()[name]), f"training changed conv.{name}, which must stay frozen"
            assert p.grad is None, f"conv.{name} received a gradient, although it is frozen"


def test_both_dials_learn_from_the_first_step():
    _, layer = make()
    first = train(layer, torch.randn(6, 3, 9), torch.randn(6, 5), steps=1)
    for name, grad in zip(("to_scale", "to_shift"), first):
        assert grad is not None and grad.abs().max() > 0, f"{name}.weight has no gradient in the first step, so it cannot start to learn"


def test_unknown_machine_after_training():
    old, layer = make()
    x, cond = torch.randn(6, 3, 9), torch.randn(6, 5)
    train(layer, x, cond)
    assert not torch.allclose(layer(x, cond), old(x), atol=1e-3), "10 steps of training did not change the output for a known machine"
    got = layer(x, torch.zeros(6, 5))
    assert torch.equal(got, old(x)), (
        f"after training, a cond of zeros gives an output that is off from conv(x) by up to {(got - old(x)).abs().max().item():.3f}; expected no change"
    )


def test_gradient_reaches_x():
    old, layer = make()
    x = torch.randn(2, 3, 9)
    left, right = x.clone().requires_grad_(), x.clone().requires_grad_()
    (layer(left, torch.randn(2, 5)) ** 2).sum().backward()
    (old(right) ** 2).sum().backward()
    assert left.grad is not None, "x received no gradient: the path through conv is cut"
    assert torch.allclose(left.grad, right.grad, atol=1e-5), "the gradient of x is not the one that conv alone would give at the start"
