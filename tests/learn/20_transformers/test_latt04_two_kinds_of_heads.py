import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def may_look(h, i, j, rule, strict, real):
    if i == j:
        return True
    return bool(real[j]) and (bool(rule[i, j]) or not bool(strict[h]))


def reference(scores, rule, strict, real):
    heads, T, _ = scores.shape
    want = torch.zeros_like(scores)
    for h in range(heads):
        for i in range(T):
            seen = [j for j in range(T) if may_look(h, i, j, rule, strict, real)]
            top = max(scores[h, i, j].item() for j in seen)
            parts = [math.exp(scores[h, i, j].item() - top) for j in seen]
            for j, part in zip(seen, parts):
                want[h, i, j] = part / sum(parts)
    return want


def check(scores, rule, strict, real):
    before = [x.clone() for x in (scores, rule, strict, real)]
    got = m.shares(scores, rule, strict, real)
    want = reference(*before)
    label = f"rule {rule.int().tolist()}, strict {strict.tolist()}, real {real.tolist()}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert not got.isnan().any(), f"{label}: there are nan among the shares: {got.tolist()}"
    assert torch.allclose(got, want, atol=1e-6), f"{label}: returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(got == 0, want == 0), f"{label}: exactly the forbidden cells must be 0, but the result is {got.tolist()}"
    same = all(torch.equal(a, b) for a, b in zip(before, (scores, rule, strict, real)))
    assert same, f"{label}: an input was changed"


BACK = torch.tensor([[True, False, False], [True, True, False], [True, True, True]])


def test_example():
    check(torch.zeros(2, 3, 3), BACK, torch.tensor([True, False]), torch.tensor([False, True, True]))


def test_as_many_heads_as_positions():
    # 3 heads, 3 positions: `strict` along the wrong axis raises no error here
    g = torch.Generator().manual_seed(1)
    check(torch.randn(3, 3, 3, generator=g), BACK, torch.tensor([False, True, True]), torch.tensor([True, True, True]))


def test_everything_is_filler():
    check(torch.ones(2, 3, 3), BACK, torch.tensor([True, False]), torch.tensor([False, False, False]))


def test_a_forbidden_score_changes_nothing():
    scores = torch.zeros(1, 3, 3)
    strict, real = torch.tensor([True]), torch.tensor([True, True, True])
    calm = m.shares(scores, BACK, strict, real)
    loud = scores.clone()
    loud[0, 0, 2] = 1000.0  # position 0 must not look at position 2
    got = m.shares(loud, BACK, strict, real)
    assert torch.equal(got, calm), f"a forbidden score of 1000 changed the shares from {calm.tolist()} to {got.tolist()}"
    assert torch.allclose(got.sum(dim=-1), torch.ones(1, 3)), f"the rows add up to {got.sum(dim=-1).tolist()}, expected 1"


def test_random_tables():
    g = torch.Generator().manual_seed(0)
    for _ in range(60):
        heads, T = (int(torch.randint(1, 5, (1,), generator=g)) for _ in range(2))
        scores = 3 * torch.randn(heads, T, T, generator=g, dtype=torch.float64)
        rule, strict, real = (torch.rand(shape, generator=g) < 0.6 for shape in ((T, T), (heads,), (T,)))
        check(scores, rule, strict, real)
