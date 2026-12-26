import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(joined, on):
    time, dim = joined.shape
    size = dim // len(on)
    want = joined.clone()
    for h, works in enumerate(on.tolist()):
        for f in range(h * size, (h + 1) * size):
            if not works:
                want[:, f] = sum(joined[t, f] for t in range(time)) / time
    return want


def check(joined, on):
    before = joined.clone()
    got = m.switch_off(joined, on)
    want = reference(before, on)
    label = f"joined of shape {tuple(joined.shape)}, on = {on.tolist()}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want), f"{label}: returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(joined, before), f"{label}: `joined` was changed"


def test_example():
    check(torch.tensor([[1.0, 2.0, 10.0, 20.0], [3.0, 4.0, 30.0, 40.0], [5.0, 9.0, 80.0, 90.0]]), torch.tensor([True, False]))


def test_as_many_numbers_per_head_as_heads():
    # 3 heads with 3 numbers each: a mask along the wrong axis raises no error here
    joined = (10 * torch.arange(4)[:, None] + torch.arange(9)).double()
    check(joined, torch.tensor([False, True, True]))
    check(joined, torch.tensor([True, True, False]))


def test_all_on_and_all_off():
    joined = torch.arange(30.0).reshape(5, 6)
    check(joined, torch.tensor([True, True, True]))
    check(joined, torch.tensor([False, False]))


def test_random():
    g = torch.Generator().manual_seed(0)
    for _ in range(50):
        time, heads, size = (int(torch.randint(1, 6, (1,), generator=g)) for _ in range(3))
        check(torch.randn(time, heads * size, generator=g, dtype=torch.float64), torch.rand(heads, generator=g) < 0.5)
