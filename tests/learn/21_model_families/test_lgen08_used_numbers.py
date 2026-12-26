import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def row_cost(row, standard):
    total = 0.0
    for a, b in zip(row, standard):
        if a == 0:
            continue
        total += math.inf if b == 0 else a * math.log2(a / b)
    return total


def check(p, standard, label):
    batch, numbers, _ = p.shape
    costs = [[row_cost(p[i, j].tolist(), standard.tolist()) for j in range(numbers)] for i in range(batch)]
    want_example = torch.tensor([sum(row) for row in costs], dtype=p.dtype)
    want_number = torch.tensor([sum(row[j] for row in costs) / batch for j in range(numbers)], dtype=p.dtype)
    result = m.code_costs(p, standard)
    assert isinstance(result, tuple) and len(result) == 2, f"{label}: expected a pair of tensors, got {type(result).__name__}"
    for name, got, want in zip(("per_example", "per_number"), result, (want_example, want_number)):
        assert got.shape == want.shape, f"{label}: {name} has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        assert torch.allclose(got, want, atol=1e-6), (
            f"{label}: p={p.tolist()}, standard={standard.tolist()}: {name} is {got.tolist()}, expected {want.tolist()}"
        )
    return result


def tables(g, *shape):
    """Random rows of probabilities along the last axis."""
    x = torch.rand(shape, generator=g, dtype=torch.float64) + 0.05
    return x / x.sum(dim=-1, keepdim=True)


def test_example():
    p = torch.tensor([[[0.5, 0.25, 0.25], [1.0, 0.0, 0.0]], [[0.5, 0.25, 0.25], [0.0, 0.0, 1.0]]])
    per_example, per_number = check(p, torch.tensor([0.5, 0.25, 0.25]), "the example")
    want = torch.tensor([1.0, 2.0]), torch.tensor([0.0, 1.5])
    assert torch.allclose(per_example, want[0], atol=1e-6), f"per_example is {per_example.tolist()}, expected [1.0, 2.0]"
    assert torch.allclose(per_number, want[1], atol=1e-6), f"per_number is {per_number.tolist()}, expected [0.0, 1.5]"


def test_random_tables_against_loops():
    g = torch.Generator().manual_seed(0)
    for batch, numbers, options in [(1, 1, 2), (2, 3, 4), (5, 2, 3), (3, 4, 2), (4, 1, 6)] * 6:
        check(tables(g, batch, numbers, options), tables(g, options), f"shape ({batch}, {numbers}, {options})")


def test_equal_lengths_on_all_axes():
    # with (3, 3, 3) a reduction along the wrong axis raises no error and has the right shape
    g = torch.Generator().manual_seed(1)
    for _ in range(10):
        check(tables(g, 3, 3, 3), tables(g, 3), "shape (3, 3, 3)")


def test_rows_with_zeros():
    g = torch.Generator().manual_seed(2)
    for _ in range(20):
        p = tables(g, 3, 2, 5) * (torch.rand(3, 2, 5, generator=g) < 0.6)
        p[..., 0] += 0.01  # no row consists of zeros only
        check(p / p.sum(dim=-1, keepdim=True), tables(g, 5), "rows with zeros")


def test_an_option_that_the_standard_table_rules_out():
    standard = torch.tensor([0.5, 0.5, 0.0], dtype=torch.float64)
    p = torch.tensor(
        [[[0.5, 0.5, 0.0], [1.0, 0.0, 0.0]], [[0.0, 0.5, 0.5], [0.5, 0.5, 0.0]]], dtype=torch.float64
    )
    per_example, per_number = check(p, standard, "standard table with a 0")
    assert per_example[1] == math.inf, f"per_example is {per_example.tolist()}, expected [1, inf]"
    assert per_number[0] == math.inf, f"per_number is {per_number.tolist()}, expected [inf, 0.5]"


def test_the_standard_table_itself_costs_nothing():
    g = torch.Generator().manual_seed(3)
    standard = tables(g, 4)
    per_example, per_number = m.code_costs(standard.expand(6, 2, 4), standard)
    assert torch.allclose(per_example, torch.zeros(6, dtype=torch.float64), atol=1e-9), (
        f"every row equals the standard table, but per_example is {per_example.tolist()}"
    )
    assert torch.allclose(per_number, torch.zeros(2, dtype=torch.float64), atol=1e-9), (
        f"every row equals the standard table, but per_number is {per_number.tolist()}"
    )
