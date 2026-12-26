import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(x, start, gate_weight, gate_bias, new_weight):
    (batch, time, features), units = x.shape, start.shape[1]
    out = torch.zeros(batch, time, units)
    for b in range(batch):
        for u in range(units):
            content = start[b, u].item()
            for t in range(time):
                score = gate_bias[u].item() + sum(x[b, t, f].item() * gate_weight[f, u].item() for f in range(features))
                new = sum(x[b, t, f].item() * new_weight[f, u].item() for f in range(features))
                write = 1 / (1 + math.exp(-score))
                content = (1 - write) * content + write * new
                out[b, t, u] = content
    return out


def test_example():
    x = torch.tensor([[[7.0, 1.0], [5.0, 0.0], [3.0, 1.0]]])
    args = torch.tensor([[2.0]]), torch.tensor([[0.0], [60.0]]), torch.tensor([-30.0]), torch.tensor([[1.0], [0.0]])
    got = m.run_memory(x, *args)
    assert got.shape == (1, 3, 1), f"the example returned shape {tuple(got.shape)}, expected (1, 3, 1)"
    assert torch.allclose(got, torch.tensor([[[7.0], [7.0], [3.0]]])), f"the example returned {got.tolist()}, expected [[[7.0], [7.0], [3.0]]]"


def test_a_quarter():
    # a score of -log(3) gives a gate of exactly 1/4
    x = torch.tensor([[[8.0]]])
    got = m.run_memory(x, torch.tensor([[4.0]]), torch.zeros(1, 1), torch.tensor([-math.log(3)]), torch.ones(1, 1))
    assert abs(got.item() - 5.0) < 1e-5, f"old content 4, new number 8, gate 0.25: got {got.item()}, expected 0.75 * 4 + 0.25 * 8 = 5"


def test_against_loops():
    gen = torch.Generator().manual_seed(0)
    for batch, time, features, units in ((2, 5, 3, 4), (3, 4, 2, 1), (1, 6, 1, 3), (4, 1, 5, 2)):
        args = (
            torch.randn(batch, time, features, generator=gen),
            torch.randn(batch, units, generator=gen),
            torch.randn(features, units, generator=gen),
            torch.randn(units, generator=gen),
            torch.randn(features, units, generator=gen),
        )
        got, want = m.run_memory(*args), reference(*args)
        label = f"x of shape {(batch, time, features)}, {units} units"
        assert got.shape == want.shape, f"{label}: returned shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        assert torch.allclose(got, want, atol=1e-5), f"{label}: returned {got.tolist()}, expected {want.tolist()}"


def test_shut_gate_keeps_content_and_gradient():
    gen = torch.Generator().manual_seed(1)
    start = torch.randn(2, 3, generator=gen, requires_grad=True)
    kept = start.detach().clone()
    x = torch.randn(2, 80, 4, generator=gen)
    got = m.run_memory(x, start, torch.zeros(4, 3), torch.full((3,), -30.0), torch.randn(4, 3, generator=gen))
    assert torch.allclose(got[:, -1], kept, atol=1e-5), f"with shut gates the content after 80 steps is {got[:, -1].tolist()}, expected the start {kept.tolist()}"
    got[:, -1].sum().backward()
    assert start.grad is not None, "no gradient reached `start`"
    assert torch.allclose(start.grad, torch.ones(2, 3)), f"with shut gates the gradient of the last content for `start` is {start.grad.tolist()}, expected all 1"
    assert torch.equal(start.detach(), kept), "`start` was changed in place"
