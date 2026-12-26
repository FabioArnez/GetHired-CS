import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(h, mask, empty):
    rows = []
    for i in range(h.shape[0]):
        row = empty
        for t in range(h.shape[1]):
            if mask[i, t]:
                row = h[i, t]
        rows.append(row)
    return torch.stack(rows)


def check(h, mask, empty):
    h_before, mask_before = h.clone(), mask.clone()
    got = m.last_real(h, mask, empty)
    want = reference(h_before, mask_before, empty)
    where = f"h of shape {tuple(h.shape)} with mask {mask_before.int().tolist()}"
    assert isinstance(got, torch.Tensor), f"{where}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{where}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert got.dtype == h.dtype, f"{where}: the result has dtype {got.dtype}, expected {h.dtype}"
    assert torch.equal(got, want), f"{where}: returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(h, h_before) and torch.equal(mask, mask_before), f"{where}: an input was changed"


def numbered(batch, time, dim):
    """Every cell says where it stands: batch, time and dim are the digits."""
    b, t, d = torch.meshgrid(torch.arange(batch), torch.arange(time), torch.arange(dim), indexing="ij")
    return (100 * (b + 1) + 10 * t + d).float()


def test_example():
    h = torch.tensor([[[1.0, 10.0], [2.0, 20.0], [3.0, 30.0]], [[4.0, 40.0], [5.0, 50.0], [6.0, 60.0]], [[7.0, 70.0], [8.0, 80.0], [9.0, 90.0]]])
    mask = torch.tensor([[True, True, False], [False, True, True], [False, False, False]])
    check(h, mask, torch.tensor([0.0, -1.0]))


def test_padding_on_the_right():
    mask = torch.tensor([[1, 1, 1, 0, 0], [1, 0, 0, 0, 0], [1, 1, 1, 1, 1]]).bool()
    check(numbered(3, 5, 2), mask, torch.zeros(2))


def test_padding_on_the_left():
    mask = torch.tensor([[0, 0, 1, 1], [0, 1, 1, 1]]).bool()
    check(numbered(2, 4, 3), mask, torch.zeros(3))


def test_padding_on_both_sides():
    mask = torch.tensor([[0, 1, 1, 0], [0, 0, 1, 0], [1, 1, 0, 0]]).bool()
    check(numbered(3, 4, 2), mask, torch.zeros(2))


def test_empty_sequences_get_the_vector_empty():
    mask = torch.tensor([[0, 0, 0], [1, 1, 0], [0, 0, 0], [1, 0, 0]]).bool()
    check(numbered(4, 3, 2), mask, torch.tensor([-7.0, 5.0]))


def test_one_position_and_one_dimension():
    check(numbered(2, 1, 1), torch.tensor([[True], [False]]), torch.tensor([3.0]))


def test_random_masks():
    g = torch.Generator().manual_seed(0)
    for _ in range(60):
        batch, time, dim = (int(torch.randint(1, 6, (1,), generator=g)) for _ in range(3))
        h = torch.randn(batch, time, dim, generator=g, dtype=torch.float64)
        mask = torch.rand(batch, time, generator=g) < 0.5
        check(h, mask, torch.randn(dim, generator=g, dtype=torch.float64))


def test_gradients_reach_only_the_picked_vectors():
    h = numbered(2, 3, 2).requires_grad_()
    mask = torch.tensor([[True, True, False], [False, False, False]])
    m.last_real(h, mask, torch.zeros(2)).sum().backward()
    want = torch.zeros(2, 3, 2)
    want[0, 1] = 1.0
    assert h.grad is not None and torch.equal(h.grad, want), f"the gradient of the sum is {h.grad}, expected {want}"
