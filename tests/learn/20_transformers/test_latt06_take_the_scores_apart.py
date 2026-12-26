import torch

from gymlib.loader import load_for

m = load_for(__file__)


def rand(*shape, seed):
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)


def make_parts(count, dim, seed):
    """Parts of two kinds in turn: one works on each position alone, one mixes a position with those before it."""
    parts = []
    for i in range(count):
        weight = rand(dim, dim, seed=100 * seed + i)
        if i % 2 == 0:
            parts.append(lambda h, w=weight: torch.tanh(h @ w))
        else:
            parts.append(lambda h, w=weight: torch.stack([h[: t + 1].mean(dim=0) for t in range(len(h))]) @ w)
    return parts


def reference(x, parts, readout):
    time, dim = x.shape
    vocab = readout.shape[1]
    streams = [x.clone()]
    for part in parts:
        streams.append(streams[-1] + part(streams[-1].clone()))
    pieces = [streams[0]] + [after - before for before, after in zip(streams, streams[1:])]
    out = torch.zeros(len(pieces), time, vocab, dtype=x.dtype)
    for t in range(time):
        length = sum(float(v) ** 2 for v in streams[-1][t]) ** 0.5
        for i, piece in enumerate(pieces):
            for w in range(vocab):
                out[i, t, w] = sum(float(piece[t, d]) * float(readout[d, w]) for d in range(dim)) / length
    return out


def check(x, parts, readout):
    before = x.clone()
    got = m.score_pieces(x, parts, readout)
    label = f"x {tuple(x.shape)}, {len(parts)} parts, readout {tuple(readout.shape)}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    shape = (len(parts) + 1, len(x), readout.shape[1])
    assert tuple(got.shape) == shape, f"{label}: the result has shape {tuple(got.shape)}, expected {shape}"
    assert torch.equal(x, before), f"{label}: `x` was changed"
    want = reference(before, parts, readout)
    for i in range(len(want)):
        source = "the input" if i == 0 else f"part {i}"
        assert torch.allclose(got[i], want[i], atol=1e-8), f"{label}: the piece of {source} is\n{got[i].tolist()}\nexpected\n{want[i].tolist()}"
    return got


def test_example():
    x = torch.tensor([[3.0, 0.0]], dtype=torch.float64)
    readout = torch.tensor([[1.0, 0.0, 2.0], [0.0, 1.0, 1.0]], dtype=torch.float64)
    got = check(x, [lambda h: torch.tensor([[0.0, 4.0]], dtype=torch.float64)], readout)
    want = torch.tensor([[[0.6, 0.0, 1.2]], [[0.0, 0.8, 0.8]]], dtype=torch.float64)
    assert torch.allclose(got, want), f"the example gave {got.tolist()}, expected {want.tolist()}"


def test_without_parts():
    check(rand(4, 3, seed=1), [], rand(3, 5, seed=2))


def test_random_models():
    for seed, (time, dim, vocab, count) in enumerate([(4, 3, 5, 1), (2, 5, 3, 2), (3, 2, 6, 4), (1, 4, 2, 3)]):
        check(rand(time, dim, seed=seed), make_parts(count, dim, seed), rand(dim, vocab, seed=50 + seed))


def test_pieces_add_up_to_the_scores():
    x, parts, readout = rand(4, 3, seed=5), make_parts(3, 3, 5), rand(3, 6, seed=6)
    stream = x
    for part in parts:
        stream = stream + part(stream)
    scores = stream / torch.linalg.vector_norm(stream, dim=-1, keepdim=True) @ readout
    total = m.score_pieces(x, parts, readout).sum(dim=0)
    assert torch.allclose(total, scores), f"the pieces add up to\n{total.tolist()}\nthe scores are\n{scores.tolist()}"


def test_every_part_is_called_once_with_the_stream():
    seen = []

    def spy(h):
        seen.append(h.detach().clone())
        return torch.ones_like(h)

    x = rand(2, 3, seed=8)
    m.score_pieces(x, [spy, spy, spy], rand(3, 4, seed=9))
    assert len(seen) == 3, f"3 parts were called {len(seen)} times in all, expected once each"
    for i, h in enumerate(seen):
        assert torch.allclose(h, x + i), f"part {i + 1} was given {h.tolist()}, expected the stream {(x + i).tolist()}"
