import torch

from gymlib.loader import load_for

m = load_for(__file__)


def expected(x, lo, hi, grad):
    """The value and the gradient of a single cell, straight from the description."""
    value = lo if x < lo else hi if x > hi else x
    if lo <= x <= hi:
        return value, grad
    after = x - 1e-3 * grad  # a small step of descent: does x come nearer to the range?
    nearer = after < x if x > hi else after > x
    return value, grad if nearer else 0.0


def check(x, lo, hi, grad):
    leaf = x.clone().requires_grad_()
    kept = grad.clone()
    label = f"x = {[round(v, 3) for v in x.flatten().tolist()]} of shape {tuple(x.shape)}, lo = {lo}, hi = {hi}"
    y = m.returning_clamp(leaf, lo, hi)
    cells = [expected(a, lo, hi, g) for a, g in zip(x.flatten().tolist(), grad.flatten().tolist())]
    want_y = torch.tensor([c[0] for c in cells], dtype=x.dtype).reshape(x.shape)
    want_g = torch.tensor([c[1] for c in cells], dtype=x.dtype).reshape(x.shape)
    assert y.shape == x.shape, f"{label}: the result has shape {tuple(y.shape)}, expected {tuple(x.shape)}"
    assert torch.equal(y, want_y), f"{label}: returned {y.tolist()}, expected {want_y.tolist()}"
    y.backward(grad)
    assert leaf.grad is not None and leaf.grad.shape == x.shape, f"{label}: x.grad is {leaf.grad}, expected shape {tuple(x.shape)}"
    assert torch.equal(leaf.grad, want_g), f"{label}, incoming gradient {kept.tolist()}: x.grad is {leaf.grad.tolist()}, expected {want_g.tolist()}"
    assert torch.equal(leaf.detach(), x), f"{label}: forward changed its input"
    assert torch.equal(grad, kept), f"{label}: backward changed the incoming gradient in place"


def test_example():
    check(torch.tensor([-2.0, -2.0, 0.5, 3.0, 3.0]), 0.0, 1.0, torch.tensor([4.0, -4.0, 4.0, 4.0, -4.0]))


def test_the_two_ends_belong_to_the_range():
    check(torch.tensor([0.0, 0.0, 1.0, 1.0]), 0.0, 1.0, torch.tensor([2.0, -2.0, 2.0, -2.0]))


def test_random_shapes():
    g = torch.Generator().manual_seed(0)
    for shape in [(1,), (7,), (3, 4), (2, 3, 5)]:
        for lo, hi in [(-1.0, 1.0), (0.5, 0.75), (-3.0, -0.5)]:
            x = 2 * torch.randn(shape, generator=g, dtype=torch.float64)
            check(x, lo, hi, torch.randn(shape, generator=g, dtype=torch.float64))


def test_a_parameter_finds_its_way_back():
    # torch.clamp gives the gradient 0 here for ever: all three start outside the range
    x = torch.tensor([3.0, -2.0, 1.5], requires_grad=True)
    target = torch.tensor([0.25, 0.5, 0.75])
    for _ in range(200):
        loss = ((m.returning_clamp(x, 0.0, 1.0) - target) ** 2).sum()
        loss.backward()
        with torch.no_grad():
            x -= 0.1 * x.grad
        x.grad = None
    assert torch.allclose(x, target, atol=1e-3), f"after 200 steps x is {x.tolist()}, expected about {target.tolist()}"


def test_does_not_push_further_out():
    # the target lies outside the range: the loss wants x to go on rising, and the clamp must stop it
    x = torch.tensor([0.5], requires_grad=True)
    for _ in range(100):
        loss = ((m.returning_clamp(x, 0.0, 1.0) - 5.0) ** 2).sum()
        loss.backward()
        with torch.no_grad():
            x -= 0.1 * x.grad
        x.grad = None
    stopped = x.item()
    assert 1.0 <= stopped < 2.0, f"x should stop soon after it leaves the range [0, 1], it is at {stopped}"
