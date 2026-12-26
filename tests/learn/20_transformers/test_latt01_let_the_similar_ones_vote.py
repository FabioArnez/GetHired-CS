import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(new, examples, labels, n_classes):
    n, d = examples.shape
    scores = [sum(examples[i, k].item() * new[k].item() for k in range(d)) / math.sqrt(d) for i in range(n)]
    top = max(scores)
    parts = [math.exp(s - top) for s in scores]
    shares = [p / sum(parts) for p in parts]
    chances = [0.0] * n_classes
    for share, label in zip(shares, labels.tolist()):
        chances[label] += share
    return torch.tensor(shares, dtype=new.dtype), torch.tensor(chances, dtype=new.dtype)


def check(new, examples, labels, n_classes):
    got = m.vote(new, examples, labels, n_classes)
    assert isinstance(got, tuple) and len(got) == 2, f"expected the pair (shares, chances), got {type(got).__name__}"
    label = f"new {tuple(new.shape)}, examples {tuple(examples.shape)}, labels {labels.tolist()}, {n_classes} classes"
    for name, have, want in zip(("shares", "chances"), got, reference(new, examples, labels, n_classes)):
        assert have.shape == want.shape, f"{label}: {name} has shape {tuple(have.shape)}, expected {tuple(want.shape)}"
        assert torch.allclose(have, want, atol=1e-6), f"{label}: {name} is {have.tolist()}, expected {want.tolist()}"


def test_example():
    new = torch.tensor([2.0, 0.0, 0.0, 0.0])
    examples = torch.tensor([[3.0, 1.0, 1.0, 0.0], [3.0, 0.0, 5.0, 1.0], [-40.0, 1.0, 0.0, 0.0], [3.0, 0.0, 0.0, 7.0]])
    check(new, examples, torch.tensor([2, 0, 1, 2]), 4)


def test_scores_are_divided_by_the_root_of_the_vector_length():
    # 9 numbers per vector and 2 examples: the scores 3 and 0 become 1 and 0
    new = torch.tensor([1.0] + [0.0] * 8)
    examples = torch.zeros(2, 9)
    examples[0, 0] = 3.0
    shares, _ = m.vote(new, examples, torch.tensor([0, 1]), 2)
    want = math.e / (math.e + 1)
    assert abs(shares[0].item() - want) < 1e-5, (
        f"scores 3 and 0 with vectors of length 9: the first share is {shares[0].item():.4f}, expected {want:.4f}"
    )


def test_a_single_example_gets_everything():
    check(torch.tensor([1.0, -2.0]), torch.tensor([[-3.0, 5.0]]), torch.tensor([1]), 3)


def test_random_examples():
    g = torch.Generator().manual_seed(0)
    for _ in range(40):
        n, d, n_classes = (int(torch.randint(1, 8, (1,), generator=g)) for _ in range(3))
        new = torch.randn(d, generator=g, dtype=torch.float64)
        examples = 2 * torch.randn(n, d, generator=g, dtype=torch.float64)
        check(new, examples, torch.randint(0, n_classes, (n,), generator=g), n_classes)


def test_chances_add_up_to_one():
    g = torch.Generator().manual_seed(1)
    _, chances = m.vote(torch.randn(16, generator=g), torch.randn(50, 16, generator=g), torch.arange(50) % 7, 9)
    assert abs(chances.sum().item() - 1) < 1e-5, f"the chances add up to {chances.sum().item()}, expected 1"
    assert chances[7:].tolist() == [0.0, 0.0], f"classes 7 and 8 have no example, but their chances are {chances[7:].tolist()}"
