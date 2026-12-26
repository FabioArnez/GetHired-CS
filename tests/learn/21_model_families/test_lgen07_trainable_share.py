import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(log_a, u, seen):
    """Plain loops over shelves and draws."""
    result = []
    for i in range(len(log_a)):
        a = math.exp(log_a[i])
        misses = [(u[i][j] ** (1 / a) - seen[i]) ** 2 for j in range(len(u[i]))]
        result.append(sum(misses) / len(misses))
    return result


def check(log_a, u, seen, label):
    got = m.expected_miss(log_a, u, seen)
    want = torch.tensor(reference(log_a.tolist(), u.tolist(), seen.tolist()), dtype=log_a.dtype)
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, rtol=1e-5, atol=1e-6), (
        f"{label}: log_a={log_a.tolist()} gave {got.tolist()}, expected {want.tolist()}"
    )


def make(g, batch, draws):
    log_a = 3 * torch.rand(batch, generator=g, dtype=torch.float64) - 1.5
    u = torch.rand(batch, draws, generator=g, dtype=torch.float64)
    seen = torch.rand(batch, generator=g, dtype=torch.float64)
    return log_a, u, seen


def test_example():
    log_a = torch.tensor([math.log(2), 0.0])
    u = torch.tensor([[0.25, 1.0, 0.25], [0.5, 0.0, 1.0]])
    got = m.expected_miss(log_a, u, torch.tensor([0.5, 0.0]))
    want = torch.tensor([0.25 / 3, 1.25 / 3])
    assert got.shape == (2,), f"the result has shape {tuple(got.shape)}, expected (2,)"
    assert torch.allclose(got, want, atol=1e-5), f"the example gave {got.tolist()}, expected {want.tolist()}"


def test_against_loops():
    g = torch.Generator().manual_seed(0)
    for batch, draws in [(1, 1), (1, 6), (4, 1), (3, 5), (7, 2)] * 6:
        check(*make(g, batch, draws), f"batch {batch}, draws {draws}")


def test_batch_equals_draws():
    # with as many shelves as draws, a parameter stretched along the wrong axis raises no error
    g = torch.Generator().manual_seed(1)
    for _ in range(10):
        check(*make(g, 4, 4), "batch 4, draws 4")


def test_many_draws_approach_the_exact_expectation():
    n = 4000
    log_a = torch.tensor([-1.0, 0.0, 1.2], dtype=torch.float64)
    seen = torch.tensor([0.3, 0.9, 0.5], dtype=torch.float64)
    u = ((torch.arange(n, dtype=torch.float64) + 0.5) / n).expand(3, n)  # spread evenly between 0 and 1
    a = log_a.exp()
    want = a / (a + 2) - 2 * seen * a / (a + 1) + seen**2
    got = m.expected_miss(log_a, u, seen)
    assert torch.allclose(got, want, atol=2e-3), (
        f"log_a={log_a.tolist()} with 4000 evenly spread numbers gave {got.tolist()}, the exact values are {want.tolist()}"
    )


def test_the_gradient_reaches_log_a():
    g = torch.Generator().manual_seed(2)
    log_a, u, seen = make(g, 5, 3)
    log_a.requires_grad_()
    got = m.expected_miss(log_a, u, seen)
    assert got.requires_grad, "the result is not connected to log_a: compute the draws from `a` and `u` with a formula"
    got.sum().backward()
    h = 1e-6
    for i in range(5):
        up, down = log_a.detach().clone(), log_a.detach().clone()
        up[i] += h
        down[i] -= h
        slope = (sum(reference(up.tolist(), u.tolist(), seen.tolist())) - sum(reference(down.tolist(), u.tolist(), seen.tolist()))) / (2 * h)
        assert abs(log_a.grad[i].item() - slope) < 1e-5, (
            f"shelf {i}, log_a={log_a[i].item():.3f}: the gradient is {log_a.grad[i].item():.5f}, expected {slope:.5f}"
        )


def test_the_same_luck_gives_the_same_result():
    g = torch.Generator().manual_seed(3)
    log_a, u, seen = make(g, 3, 4)
    first, second = m.expected_miss(log_a, u, seen), m.expected_miss(log_a, u, seen)
    assert torch.equal(first, second), "two calls with the same `u` differ: the function must not draw anything itself"
