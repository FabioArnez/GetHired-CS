import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(takings):
    kept = takings.clone()
    got = m.week_rows(takings)
    shops, days = kept.shape
    rows = [kept[s, 7 * w : 7 * w + 7].tolist() for w in range(days // 7) for s in range(shops)]
    label = f"week_rows(a tensor of shape {tuple(kept.shape)})"
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert tuple(got.shape) == (len(rows), 7), f"{label} has shape {tuple(got.shape)}, expected {(len(rows), 7)}"
    for i, want in enumerate(rows):
        where = f"row {i} (week {i // shops}, shop {i % shops})"
        assert got[i].tolist() == want, f"{label}: {where} is {got[i].tolist()}, expected {want}"
    assert got.dtype == kept.dtype, f"{label} has dtype {got.dtype}, expected {kept.dtype}"
    assert torch.equal(takings, kept), f"{label} changed its input"


def test_example():
    check(torch.stack([torch.arange(1, 15), torch.arange(21, 35)]))


def test_sorted_by_week_and_not_by_shop():
    # a reshape alone has the right shape here, (6, 7), and sorts the rows by shop
    check(torch.arange(42).view(3, 14))


def test_one_shop_and_one_week():
    check(torch.arange(28).view(1, 28))
    check(torch.arange(28).view(4, 7))


def test_random_sizes():
    gen = torch.Generator().manual_seed(0)
    for _ in range(40):
        shops, weeks = torch.randint(1, 6, (2,), generator=gen).tolist()
        check(torch.rand(shops, weeks * 7, generator=gen))


def test_input_that_is_not_contiguous():
    # one row per day: the transpose has the numbers of a shop spread over the block
    check(torch.arange(84).view(21, 4).transpose(0, 1))
