import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(weight, heads, groups):
    rows, width = weight.shape
    size, per_group = rows // heads, heads // groups
    out = torch.zeros(groups * size, width, dtype=weight.dtype)
    for g in range(groups):
        for h in range(g * per_group, (g + 1) * per_group):
            for r in range(size):
                out[g * size + r] += weight[h * size + r] / per_group
    return out


def check(weight, heads, groups):
    kept = weight.clone()
    got = m.average_key_heads(weight, heads, groups)
    label = f"average_key_heads(weight of shape {tuple(weight.shape)}, heads={heads}, groups={groups})"
    want = reference(kept, heads, groups)
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label} has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, atol=1e-5), f"{label} with weight\n{kept.tolist()}\nreturned\n{got.tolist()}\nexpected\n{want.tolist()}"
    assert torch.equal(weight, kept), f"{label} changed `weight`"


def test_examples():
    got = m.average_key_heads(torch.tensor([[1.0, 0.0], [3.0, 2.0], [5.0, 5.0], [7.0, 1.0]]), 4, 2)
    assert got.tolist() == [[2.0, 1.0], [6.0, 3.0]], f"the first example returned {got.tolist()}, expected [[2, 1], [6, 3]]"
    got = m.average_key_heads(torch.tensor([[1.0], [10.0], [3.0], [30.0]]), 2, 1)
    assert got.tolist() == [[2.0], [20.0]], f"the second example returned {got.tolist()}, expected [[2], [20]]"


def test_the_rows_of_one_head_stay_apart():
    # 6 heads of size 2 in 2 groups of 3: every row says its head (tens) and its place in the head (ones)
    weight = torch.tensor([[10.0 * h + r] for h in range(6) for r in range(2)])  # (12, 1)
    check(weight, 6, 2)


def test_as_many_groups_as_heads_changes_nothing():
    weight = torch.randn(12, 5, generator=torch.Generator().manual_seed(0))
    got = m.average_key_heads(weight, 4, 4)
    assert torch.allclose(got, weight), f"with groups == heads the table must stay as it is, got\n{got.tolist()}\nfor\n{weight.tolist()}"


def test_random_tables():
    gen = torch.Generator().manual_seed(1)
    for _ in range(40):
        groups, per_group, size, width = torch.randint(1, 5, (4,), generator=gen).tolist()
        heads = groups * per_group
        check(torch.randn(heads * size, width, generator=gen), heads, groups)
