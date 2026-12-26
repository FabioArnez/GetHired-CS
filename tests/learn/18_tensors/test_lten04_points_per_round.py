import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(points, rounds, n_rounds):
    kept_points, kept_rounds = points.clone(), rounds.clone()
    got = m.points_per_round(points, rounds, n_rounds)
    players, plays = kept_points.shape
    want = [[0] * n_rounds for _ in range(players)]
    for p in range(players):
        for i in range(plays):
            if kept_rounds[p, i] >= 0:
                want[p][int(kept_rounds[p, i])] += kept_points[p, i].item()
    label = f"points_per_round({kept_points.tolist()}, {kept_rounds.tolist()}, {n_rounds})"
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert tuple(got.shape) == (players, n_rounds), f"{label} has shape {tuple(got.shape)}, expected {(players, n_rounds)}"
    assert got.dtype == kept_points.dtype, f"{label} has dtype {got.dtype}, expected {kept_points.dtype}"
    assert torch.allclose(got.double(), torch.tensor(want).double()), f"{label} returned {got.tolist()}, expected {want}"
    assert torch.equal(points, kept_points), f"{label} changed `points`"
    assert torch.equal(rounds, kept_rounds), f"{label} changed `rounds`"


def test_example():
    check(torch.tensor([[5, 3, 1], [4, 9, 9]]), torch.tensor([[0, 2, 0], [1, -1, -1]]), 4)


def test_several_plays_in_one_round():
    check(torch.tensor([[1, 2, 3, 4], [5, 6, 7, 8]]), torch.tensor([[1, 1, 1, 1], [2, 0, 2, 0]]), 3)


def test_unused_places_do_not_count():
    # the leftovers under the round -1 must not end up in round 0, nor in the last round
    check(torch.tensor([[7, 100, 100], [100, 100, 100]]), torch.tensor([[1, -1, -1], [-1, -1, -1]]), 2)


def test_random_games():
    gen = torch.Generator().manual_seed(0)
    for n in range(40):
        players, plays, n_rounds = torch.randint(1, 7, (3,), generator=gen).tolist()
        points = torch.randint(-9, 10, (players, plays), generator=gen)
        rounds = torch.randint(-1, n_rounds, (players, plays), generator=gen)
        check(points / 2 if n % 2 else points, rounds, n_rounds)
