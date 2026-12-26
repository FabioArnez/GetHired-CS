import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(votes):
    votes = np.array(votes)
    kept = votes.copy()
    result = m.shares_and_winner(votes)
    label = f"shares_and_winner({kept.tolist()})"
    assert isinstance(result, tuple) and len(result) == 2, f"{label} must return (shares, winner), got {result!r}"
    shares, winner = result
    want_shares = np.array([[v / sum(row) for v in row] for row in kept.tolist()])
    want_winner = np.array([row.index(max(row)) for row in kept.tolist()])
    assert shares.shape == kept.shape, f"{label}: shares has shape {shares.shape}, expected {kept.shape}"
    assert winner.shape == (kept.shape[0],), f"{label}: winner has shape {winner.shape}, expected {(kept.shape[0],)}"
    assert np.allclose(shares, want_shares), f"{label}: shares {shares.tolist()}, expected {want_shares.tolist()}"
    assert np.array_equal(winner, want_winner), f"{label}: winner {winner.tolist()}, expected {want_winner.tolist()}"
    assert np.array_equal(votes, kept), f"{label} changed its input to {votes.tolist()}"


def test_example():
    check([[1, 3, 0], [5, 2, 3]])


def test_as_many_districts_as_parties():
    # a total of shape (3,) would divide without an error here, by the totals of the wrong rows
    check([[1, 1, 2], [10, 0, 0], [3, 3, 4]])


def test_a_tie_goes_to_the_smaller_column():
    check([[2, 5, 5, 1], [4, 4, 4, 4]])


def test_one_district_and_one_party():
    check([[2, 6, 2]])
    check([[3], [8]])


def test_random_tables():
    rng = np.random.default_rng(3)
    for _ in range(60):
        votes = rng.integers(0, 20, size=(int(rng.integers(1, 7)), int(rng.integers(1, 6))))
        votes[:, 0] += 1  # every district has at least one vote
        check(votes)
