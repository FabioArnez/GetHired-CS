import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(prices, baskets, amounts):
    got = m.basket_cost(prices, baskets, amounts)
    assert isinstance(got, tuple) and len(got) == 2, f"expected the pair (piece, total), got {type(got).__name__}"
    piece, total = got
    customers, places = baskets.shape
    label = f"with prices {tuple(prices.shape)} and baskets {tuple(baskets.shape)}"
    assert tuple(piece.shape) == (customers, places), f"{label}: piece has shape {tuple(piece.shape)}, expected {(customers, places)}"
    assert tuple(total.shape) == (customers,), f"{label}: total has shape {tuple(total.shape)}, expected {(customers,)}"
    want_piece = torch.tensor([[prices[c, int(a)].item() for a in baskets[c]] for c in range(customers)])
    want_total = torch.tensor(
        [sum(want_piece[c, p].item() * amounts[c, p].item() for p in range(places)) for c in range(customers)]
    )
    assert torch.allclose(piece, want_piece), f"{label}: piece is {piece.tolist()}, expected {want_piece.tolist()}"
    assert torch.allclose(total, want_total), f"{label}: total is {total.tolist()}, expected {want_total.tolist()}"


def test_example():
    prices = torch.tensor([[2.0, 5.0, 1.0, 4.0], [3.0, 4.0, 2.0, 6.0]])
    baskets = torch.tensor([[3, 1, 3], [2, 0, 0]])
    amounts = torch.tensor([[1, 2, 1], [5, 1, 0]])
    check(prices, baskets, amounts)


def test_more_places_than_articles():
    prices = torch.tensor([[1.0, 10.0], [2.0, 20.0], [3.0, 30.0]])
    baskets = torch.tensor([[0, 1, 1, 0], [1, 1, 1, 1], [0, 0, 0, 1]])
    amounts = torch.tensor([[1, 1, 1, 1], [0, 0, 0, 2], [4, 0, 1, 1]])
    check(prices, baskets, amounts)


def test_random_baskets():
    gen = torch.Generator().manual_seed(0)
    for _ in range(40):
        customers, articles, places = torch.randint(1, 7, (3,), generator=gen).tolist()
        prices = torch.randint(1, 40, (customers, articles), generator=gen) / 4
        baskets = torch.randint(0, articles, (customers, places), generator=gen)
        amounts = torch.randint(0, 5, (customers, places), generator=gen)
        check(prices, baskets * (amounts > 0), amounts)
