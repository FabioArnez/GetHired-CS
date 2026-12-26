import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(x, real, table):
    out = x.clone()
    for b in range(x.shape[0]):
        position = 0
        for t in range(x.shape[1]):
            if real[b, t]:
                out[b, t] = x[b, t] + table[position]
                position += 1
    return out


def check(x, real, table):
    kept = x.clone()
    got = m.add_positions(x, real, table)
    label = f"add_positions with x {tuple(x.shape)}, table {tuple(table.shape)} and real = {real.int().tolist()}"
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert got.shape == x.shape, f"{label} has shape {tuple(got.shape)}, expected {tuple(x.shape)}"
    want = reference(kept, real, table)
    assert torch.allclose(got, want, atol=1e-5), f"{label} returned\n{got.tolist()}\nexpected\n{want.tolist()}"
    assert torch.equal(x, kept), f"{label} changed its input `x`"


def rand(*shape, seed):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def test_example():
    real = torch.tensor([[False, False, True, True], [True, True, True, False]])
    got = m.add_positions(torch.ones(2, 4, 1), real, torch.tensor([[10.0], [20.0], [30.0]]))
    want = [[[1.0], [1.0], [11.0], [21.0]], [[11.0], [21.0], [31.0], [1.0]]]
    assert got.tolist() == want, f"the example returned {got.tolist()}, expected {want}"


def test_padding_in_front_and_behind():
    # one text of 3 tokens, with the padding in every possible place around it; the table has 3 rows only
    real = torch.tensor([[1, 1, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 1, 1]]).bool()
    check(rand(3, 5, 2, seed=0), real, rand(3, 2, seed=1))


def test_the_same_text_gets_the_same_vectors():
    text, table = rand(1, 3, 4, seed=2), rand(6, 4, seed=3)
    alone = m.add_positions(text, torch.ones(1, 3).bool(), table)
    padded = torch.cat([torch.zeros(1, 2, 4), text], dim=1)  # (1, 5, 4): two places of padding in front
    got = m.add_positions(padded, torch.tensor([[0, 0, 1, 1, 1]]).bool(), table)[:, 2:]
    assert torch.allclose(got, alone), f"with padding in front the text became\n{got.tolist()}\nwithout padding it is\n{alone.tolist()}"


def test_no_real_token():
    check(rand(2, 3, 2, seed=4), torch.tensor([[0, 0, 0], [0, 1, 0]]).bool(), rand(1, 2, seed=5))


def test_random_batches():
    gen = torch.Generator().manual_seed(6)
    for n in range(40):
        batch, time, dim = (int(torch.randint(1, 6, (), generator=gen)) for _ in range(3))
        real = torch.rand(batch, time, generator=gen) < 0.7
        rows = max(int(real.sum(dim=1).max()), 1)  # as short as the longest text allows
        check(rand(batch, time, dim, seed=10 + n), real, rand(rows, dim, seed=100 + n))
