import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def make_experts(n, calls):
    """n different functions that note the batches they are called with."""

    def make(e):
        def expert(batch):
            calls.append((e, batch.detach().clone()))
            return (e + 2) * batch.flip(1) - e

        return expert

    return [make(e) for e in range(n)]


def reference(x, scores, capacity):
    tokens, width = x.shape
    n = scores.shape[1]
    out, load, batches = torch.zeros(tokens, width), [0] * n, [[] for _ in range(n)]
    for t in range(tokens):
        row = scores[t].tolist()
        e = row.index(max(row))
        if load[e] == capacity:
            continue
        load[e] += 1
        batches[e].append(x[t].tolist())
        p = math.exp(row[e] - max(row)) / sum(math.exp(s - max(row)) for s in row)
        for w in range(width):
            out[t, w] = p * ((e + 2) * x[t, width - 1 - w].item() - e)
    return out, load, batches


def check(x, scores, capacity):
    calls = []
    got = m.route(x, scores, make_experts(scores.shape[1], calls), capacity)
    want, load, batches = reference(x, scores, capacity)
    label = f"{x.shape[0]} tokens of width {x.shape[1]}, {scores.shape[1]} experts, capacity {capacity}, scores {scores.tolist()}"
    assert isinstance(got, tuple) and len(got) == 2, "route must return the pair (out, load)"
    out, got_load = got
    assert out.shape == x.shape, f"{label}: out has shape {tuple(out.shape)}, expected {tuple(x.shape)}"
    assert got_load.dtype == torch.int64, f"{label}: load has dtype {got_load.dtype}, expected torch.int64"
    assert got_load.tolist() == load, f"{label}: load is {got_load.tolist()}, expected {load}"
    assert torch.allclose(out, want, atol=1e-4), f"{label}: out is {out.tolist()}, expected {want.tolist()}"
    return calls, batches, label


def random_case(gen):
    tokens, width, experts, capacity = (int(torch.randint(lo, hi, (1,), generator=gen)) for lo, hi in ((1, 9), (1, 5), (1, 5), (1, 6)))
    return torch.randn(tokens, width, generator=gen), torch.randn(tokens, experts, generator=gen), capacity


def test_example():
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    scores = torch.tensor([[0.0, 0.1], [9.0, 0.0], [0.0, 0.1]])
    experts = [lambda t: 10 * t, lambda t: -t]
    p = 1 / (1 + math.exp(-0.1))
    for capacity, want, load in (
        (2, [[-p, -2 * p], [30.0, 40.0], [-5 * p, -6 * p]], [1, 2]),
        (1, [[-p, -2 * p], [30.0, 40.0], [0.0, 0.0]], [1, 1]),
    ):
        out, got_load = m.route(x, scores, experts, capacity)
        assert got_load.tolist() == load, f"example with capacity {capacity}: load {got_load.tolist()}, expected {load}"
        assert torch.allclose(out, torch.tensor(want), atol=1e-2), f"example with capacity {capacity}: out {out.tolist()}, expected {want}"


def test_against_loops():
    gen = torch.Generator().manual_seed(0)
    for _ in range(60):
        check(*random_case(gen))


def test_experts_see_only_their_tokens():
    gen = torch.Generator().manual_seed(1)
    for _ in range(40):
        calls, batches, label = check(*random_case(gen))
        want = [e for e, rows in enumerate(batches) if rows]
        got = sorted(e for e, _ in calls)
        assert got == want, f"{label}: the experts called were {got}, expected each of {want} once"
        for e, batch in calls:
            assert batch.tolist() == batches[e], f"{label}: expert {e} was called with {batch.tolist()}, expected {batches[e]}"


def test_everybody_wants_the_same_expert():
    x = torch.arange(1.0, 13.0).view(6, 2)
    scores = torch.tensor([[0.0, 1.0, 0.5]]).repeat(6, 1)
    calls, _, _ = check(x, scores, 4)
    assert len(calls) == 1, f"only one expert has work to do, but {len(calls)} calls were made"


def test_gradient_reaches_the_scores():
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    scores = torch.tensor([[1.0, 0.0], [2.0, 0.0], [0.0, 1.0]], requires_grad=True)
    out, _ = m.route(x, scores, [lambda t: t, lambda t: 2 * t], 1)
    out.sum().backward()
    assert scores.grad is not None, "no gradient reached `scores`"
    size = scores.grad.abs().sum(dim=1)
    assert size[0] > 0 and size[2] > 0, f"the scores of tokens that were served need a gradient, got {scores.grad.tolist()}"
    assert size[1] == 0, f"token 1 was turned away, so its scores should get no gradient, got {scores.grad.tolist()}"
