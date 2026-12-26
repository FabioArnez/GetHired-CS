import torch

from gymlib.loader import load_for

m = load_for(__file__)

SHAPES = [(1, 1), (2, 5), (3, 2, 4), (4, 3, 2, 5), (2, 1, 3)]


def zero_model(x, t):
    return torch.zeros_like(x)


def loops(model, picture, noise, t):
    """One picture at a time, so no shape has to stretch."""
    result = []
    for i in range(len(t)):
        time = t[i].item()
        mixed = (1 - time) * picture[i] + time * noise[i]
        answer = model(mixed[None], t[i : i + 1])[0]
        result.append(((answer - (noise[i] - picture[i])) ** 2).mean())
    return torch.stack(result)


def make(g, shape):
    picture = torch.randn(shape, generator=g, dtype=torch.float64)
    noise = torch.randn(shape, generator=g, dtype=torch.float64)
    return picture, noise, torch.rand(shape[0], generator=g, dtype=torch.float64)


def check(model, picture, noise, t):
    got = m.line_loss(model, picture, noise, t)
    want = loops(model, picture, noise, t)
    label = f"pictures of shape {tuple(picture.shape)}, t={[round(v, 3) for v in t.tolist()]}"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, atol=1e-9), f"{label}: returned {got.tolist()}, expected {want.tolist()}"


def test_example():
    picture = torch.tensor([[2.0, 0.0], [2.0, 0.0]])
    noise = torch.tensor([[-1.0, 1.0], [-1.0, 1.0]])
    seen = []

    def model(x, t):
        seen.append(x.tolist())
        return torch.zeros_like(x)

    got = m.line_loss(model, picture, noise, torch.tensor([0.5, 0.0]))
    assert seen == [[[0.5, 0.5], [2.0, 0.0]]], f"the model was given {seen}, expected one call with [[0.5, 0.5], [2, 0]]"
    assert got.tolist() == [5.0, 5.0], f"the loss is {got.tolist()}, expected [5.0, 5.0]"


def test_every_shape_with_a_model_that_uses_both_inputs():
    g = torch.Generator().manual_seed(0)

    def model(x, t):
        assert t.shape == (x.shape[0],), f"the model was given times of shape {tuple(t.shape)}, expected ({x.shape[0]},)"
        return 0.5 * x**2 - x * (1 + t).reshape(-1, *[1] * (x.ndim - 1))

    for shape in SHAPES * 5:
        check(model, *make(g, shape))


def test_batch_as_large_as_the_width():
    # t of shape (4,) fits the last axis of (4, 3, 4) without an error, and is wrong there
    g = torch.Generator().manual_seed(1)
    for shape in [(4, 3, 4), (3, 3), (5, 2, 1, 5)]:
        check(lambda x, t: x, *make(g, shape))


def test_a_perfect_model_has_no_loss():
    g = torch.Generator().manual_seed(2)
    picture, noise, t = make(g, (3, 2, 4))
    got = m.line_loss(lambda x, times: noise - picture, picture, noise, t)
    assert torch.allclose(got, torch.zeros(3, dtype=torch.float64), atol=1e-12), (
        f"a model that answers noise - picture has the loss {got.tolist()}, expected zeros"
    )


def test_both_ends_of_the_line():
    g = torch.Generator().manual_seed(3)
    picture, noise, _ = make(g, (2, 3, 5))
    seen = []

    def model(x, t):
        seen.append(x)
        return torch.zeros_like(x)

    m.line_loss(model, picture, noise, torch.tensor([0.0, 1.0], dtype=torch.float64))
    assert torch.allclose(seen[0][0], picture[0]), "at t = 0 the model must be given the picture itself"
    assert torch.allclose(seen[0][1], noise[1]), "at t = 1 the model must be given the noise itself"


def test_the_gradient_reaches_the_model():
    g = torch.Generator().manual_seed(4)
    picture, noise, t = make(g, (3, 4))
    w = torch.tensor(0.7, dtype=torch.float64, requires_grad=True)
    m.line_loss(lambda x, times: w * x, picture, noise, t).sum().backward()
    want = torch.autograd.grad(loops(lambda x, times: w * x, picture, noise, t).sum(), w)[0]
    assert w.grad is not None and torch.allclose(w.grad, want), f"the gradient is {w.grad}, expected {want}"
