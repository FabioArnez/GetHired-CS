import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(wanted, times, readings, width):
    rows = []
    for w in wanted.tolist():
        scores = [-((w - t) ** 2) / (2 * width**2) for t in times.tolist()]
        parts = [math.exp(s - max(scores)) for s in scores]
        rows.append([sum(p * r for p, r in zip(parts, column)) / sum(parts) for column in readings.T.tolist()])
    return torch.tensor(rows, dtype=readings.dtype)


def check(wanted, times, readings, width):
    before = [x.clone() for x in (wanted, times, readings)]
    got = m.estimate(wanted, times, readings, width)
    want = reference(wanted, times, readings, width)
    label = f"wanted {wanted.tolist()}, times {times.tolist()}, width {width}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, rtol=1e-4, atol=1e-4), f"{label}: returned {got.tolist()}, expected {want.tolist()}"
    same = all(torch.equal(a, b) for a, b in zip(before, (wanted, times, readings)))
    assert same, f"{label}: an input was changed"


TIMES = torch.tensor([0.0, 2.0, 50.0])
READINGS = torch.tensor([[10.0, 1.0], [20.0, 3.0], [90.0, 5.0]])


def test_examples():
    check(torch.tensor([1.0, 50.0]), TIMES, READINGS, 1.0)
    check(torch.tensor([-70.0]), TIMES, READINGS, 1.0)


def test_far_from_every_measurement():
    got = m.estimate(torch.tensor([5000.0, -900.0, 1.0]), TIMES, READINGS, 0.5)
    assert not got.isnan().any(), f"wanted moments far from every measurement gave nan: {got.tolist()}"
    want = torch.tensor([[90.0, 5.0], [10.0, 1.0], [15.0, 2.0]])
    assert torch.allclose(got, want), f"returned {got.tolist()}, expected {want.tolist()}"


def test_a_station_that_never_changes():
    readings = torch.full((3, 1), 7.0)
    got = m.estimate(torch.tensor([0.5, 1.0, 20.0, 30.0]), TIMES, readings, 10.0)
    assert got.shape == (4, 1), f"4 wanted moments and 1 station: shape {tuple(got.shape)}, expected (4, 1)"
    assert torch.allclose(got, torch.full((4, 1), 7.0)), f"a station that always shows 7 was estimated as {got.tolist()}"


def test_a_large_width_gives_the_mean():
    got = m.estimate(torch.tensor([1.0, 3.0]), TIMES, READINGS, 1e5)
    want = READINGS.mean(dim=0).expand(2, 2)
    assert torch.allclose(got, want, rtol=1e-4), f"with a huge width: {got.tolist()}, expected the means {want.tolist()}"


def test_random_records():
    g = torch.Generator().manual_seed(0)
    for _ in range(60):
        n, count, stations = (int(torch.randint(1, 7, (1,), generator=g)) for _ in range(3))
        times = 10 * torch.rand(n, generator=g, dtype=torch.float64)
        wanted = 10 * torch.rand(count, generator=g, dtype=torch.float64)
        readings = torch.randn(n, stations, generator=g, dtype=torch.float64)
        check(wanted, times, readings, 0.2 + 3 * torch.rand(1, generator=g).item())
