import torch

from gymlib.loader import load_for

m = load_for(__file__)


def make(words=7, width=4, rank=2, seed=0):
    torch.manual_seed(seed)
    table = torch.randn(words, width)
    return table.clone(), m.CorrectedTable(table, rank)


def train(layer, ids, steps=20, seed=5):
    """A few steps of Adam towards random vectors, on the words in `ids` only."""
    want = torch.randn(*ids.shape, layer.table.shape[1], generator=torch.Generator().manual_seed(seed))
    opt = torch.optim.Adam(layer.parameters(), lr=0.05)
    losses = []
    for _ in range(steps):
        opt.zero_grad()
        loss = ((layer(ids) - want) ** 2).mean()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return losses


def test_parameters():
    for words, width, rank in ((7, 4, 2), (3, 5, 1), (6, 2, 3)):
        _, layer = make(words, width, rank)
        got = {name: tuple(p.shape) for name, p in layer.named_parameters()}
        want = {"own": (words, rank), "shared": (rank, width)}
        assert got == want, f"CorrectedTable of ({words}, {width}) with rank={rank}: the parameters are {got}, expected {want}"


def test_unchanged_at_the_start():
    table, layer = make()
    ids = torch.tensor([[0, 3, 3], [6, 1, 2]])
    got = layer(ids)
    assert got.shape == (2, 3, 4), f"ids of shape (2, 3) gave shape {tuple(got.shape)}, expected (2, 3, 4)"
    assert torch.equal(got, table[ids]), "a new CorrectedTable must return exactly the old vectors: the correction has to be 0"


def test_example():
    layer = m.CorrectedTable(torch.tensor([[1.0, 1.0, 1.0], [5.0, 5.0, 5.0]]), 1)
    with torch.no_grad():
        layer.own.copy_(torch.tensor([[0.0], [2.0]]))
        layer.shared.copy_(torch.tensor([[1.0, 0.0, 3.0]]))
    got = layer(torch.tensor([1, 0])).tolist()
    assert got == [[7.0, 5.0, 11.0], [1.0, 1.0, 1.0]], f"the example returned {got}, expected [[7, 5, 11], [1, 1, 1]]"


def test_against_loops():
    gen = torch.Generator().manual_seed(1)
    for words, width, rank, shape in ((7, 4, 2, (2, 3)), (3, 5, 1, (4,)), (6, 2, 3, (2, 1, 5)), (5, 3, 4, (1, 6))):
        table, layer = make(words, width, rank)
        with torch.no_grad():
            layer.own.copy_(torch.randn(words, rank, generator=gen))
            layer.shared.copy_(torch.randn(rank, width, generator=gen))
        ids = torch.randint(0, words, shape, generator=gen)
        got = layer(ids)
        label = f"table ({words}, {width}), rank={rank}, ids of shape {shape}"
        assert got.shape == (*shape, width), f"{label}: the result has shape {tuple(got.shape)}, expected {(*shape, width)}"
        rows = []
        for i in ids.flatten().tolist():
            row = table[i].clone()
            for k in range(rank):
                row += layer.own[i, k].detach() * layer.shared[k].detach()
            rows.append(row)
        want = torch.stack(rows).reshape(*shape, width)
        assert torch.allclose(got, want, atol=1e-5), f"{label}: returned\n{got.tolist()}\nexpected\n{want.tolist()}"


def test_it_learns():
    table, layer = make()
    losses = train(layer, torch.tensor([[0, 3, 3], [5, 1, 0]]), steps=60)
    assert losses[-1] < 0.8 * losses[0], (
        f"60 steps moved the loss from {losses[0]:.3f} to {losses[-1]:.3f}; it should fall. Are both parameters zero?"
    )
    assert torch.equal(layer.table, table), "training changed `table`, which must stay frozen"


def test_unseen_words_keep_their_vectors():
    table, layer = make()
    train(layer, torch.tensor([[0, 3, 3], [5, 1, 0]]))
    unseen = torch.tensor([2, 4, 6])
    got = layer(unseen)
    assert torch.equal(got, table[unseen]), (
        "words 2, 4 and 6 never occurred in training, and still their vectors changed by up to "
        f"{(got - table[unseen]).abs().max().item():.3f}. Which of the two parameters is touched by every step?"
    )
