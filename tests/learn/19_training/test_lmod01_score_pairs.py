import torch

from gymlib.loader import load_for

m = load_for(__file__)


def shapes(state):
    return {name: tuple(t.shape) for name, t in state.items()}


def reference(scorer, readers, books):
    weight, bias = scorer.weight.detach(), scorer.bias.detach()
    out = torch.zeros(len(readers), len(books))
    for i in range(len(readers)):
        for j in range(len(books)):
            for p in range(weight.shape[0]):
                for q in range(weight.shape[1]):
                    out[i, j] += readers[i, p] * weight[p, q] * books[j, q]
            out[i, j] += bias
    return out


def test_names_and_shapes():
    for left, right in ((2, 3), (5, 1), (1, 4)):
        scorer = m.PairScorer(left, right)
        want = {"weight": (left, right), "bias": ()}
        got = shapes(scorer.state_dict())
        assert got == want, f"PairScorer({left}, {right}).state_dict() holds {got}, expected {want}"
        got = shapes(dict(scorer.named_parameters()))
        assert got == want, f"PairScorer({left}, {right}).named_parameters() gives {got}, expected {want}"


def test_starting_values():
    torch.manual_seed(3)
    scorer = m.PairScorer(4, 6)
    torch.manual_seed(3)
    want = torch.randn(4, 6) / 24**0.5
    assert torch.allclose(scorer.weight, want), "`weight` must start as the given tensor `start`"
    assert scorer.bias.item() == 0, f"`bias` starts at {scorer.bias.item()}, expected 0"


def test_example():
    scorer = m.PairScorer(2, 3)
    scorer.load_state_dict({"weight": torch.tensor([[1.0, 0.0, 2.0], [0.0, 1.0, 0.0]]), "bias": torch.tensor(10.0)})
    got = scorer(torch.tensor([[1.0, 1.0]]), torch.tensor([[1.0, 1.0, 1.0], [0.0, 3.0, 0.0]]))
    assert got.tolist() == [[14.0, 13.0]], f"the example returned {got.tolist()}, expected [[14.0, 13.0]]"


def test_against_loops():
    torch.manual_seed(0)
    for left, right, n, k in ((2, 3, 4, 5), (3, 2, 1, 6), (1, 4, 3, 2), (4, 1, 2, 1), (3, 5, 6, 4)):
        scorer = m.PairScorer(left, right)
        with torch.no_grad():
            scorer.bias.fill_(0.5)
        readers, books = torch.randn(n, left), torch.randn(k, right)
        got = scorer(readers, books)
        label = f"PairScorer({left}, {right}) with readers {tuple(readers.shape)} and books {tuple(books.shape)}"
        assert got.shape == (n, k), f"{label} returned shape {tuple(got.shape)}, expected {(n, k)}"
        want = reference(scorer, readers, books)
        assert torch.allclose(got, want, atol=1e-5), f"{label} returned\n{got.tolist()}\nexpected\n{want.tolist()}"


def test_gradients_arrive():
    torch.manual_seed(1)
    scorer = m.PairScorer(2, 3)
    readers, books = torch.randn(4, 2), torch.randn(5, 3)
    scorer(readers, books).sum().backward()
    assert scorer.weight.grad is not None and scorer.bias.grad is not None, "after backward() a parameter has no gradient"
    want = torch.outer(readers.sum(dim=0), books.sum(dim=0))  # d(sum of all scores) / d weight[p, q]
    assert torch.allclose(scorer.weight.grad, want, atol=1e-5), f"weight.grad is {scorer.weight.grad.tolist()}, expected {want.tolist()}"
    assert scorer.bias.grad.item() == 20, f"bias.grad is {scorer.bias.grad.item()}, expected 20: the bias is in all 4 * 5 scores"


def test_an_optimizer_can_train_it():
    torch.manual_seed(2)
    scorer = m.PairScorer(2, 3)
    readers, books, want = torch.randn(6, 2), torch.randn(7, 3), torch.randn(6, 7)
    opt = torch.optim.SGD(scorer.parameters(), lr=0.05)
    losses = []
    for _ in range(20):
        opt.zero_grad()
        loss = ((scorer(readers, books) - want) ** 2).mean()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    assert losses[-1] < losses[0], f"20 steps moved the loss from {losses[0]:.3f} to {losses[-1]:.3f}; it should fall"
