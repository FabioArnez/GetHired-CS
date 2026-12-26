import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(p, ratio):
    p = torch.as_tensor(p, dtype=torch.float64)
    before = p.clone()
    got = m.near_the_best(p, ratio)
    label = f"near_the_best({before.tolist()}, {ratio})"
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    want = []
    for row in before.tolist():
        limit = ratio * max(row)
        total = sum(v for v in row if v >= limit)
        want.append([v / total if v >= limit else 0.0 for v in row])
    want = torch.tensor(want, dtype=torch.float64)
    assert got.shape == want.shape, f"{label} has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, atol=1e-9), f"{label} returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(p, before), f"{label} changed its input"
    return got


def test_examples():
    row = [0.5, 0.25, 0.125, 0.125]
    got = check([row], 0.5)
    assert torch.allclose(got, torch.tensor([[2 / 3, 1 / 3, 0, 0]], dtype=torch.float64)), f"the first example gave {got.tolist()}"
    assert check([row], 0.75).tolist() == [[1.0, 0.0, 0.0, 0.0]]
    assert check([[0.25] * 4], 0.75).tolist() == [[0.25] * 4]


def test_every_row_has_its_own_limit():
    # a limit taken from the whole table (or from the wrong row) cuts the flat row to nothing
    check([[0.0, 0.875, 0.125], [0.25, 0.375, 0.375]], 0.5)


def test_as_many_texts_as_tokens():
    # shape (3, 3): a limit without keepdim would fit and compare with the wrong rows
    check([[0.75, 0.125, 0.125], [0.25, 0.25, 0.5], [0.375, 0.3125, 0.3125]], 0.6)


def test_only_the_best():
    check([[0.125, 0.5, 0.375], [0.5, 0.5, 0.0]], 1.0)


def test_random_rows():
    g = torch.Generator().manual_seed(0)
    for batch, vocab in ((1, 5), (2, 7), (4, 3), (6, 10)):
        for ratio in (0.05, 0.3, 0.8):
            scores = 2 * torch.randn(batch, vocab, generator=g, dtype=torch.float64)
            check(scores.softmax(dim=1), ratio)
