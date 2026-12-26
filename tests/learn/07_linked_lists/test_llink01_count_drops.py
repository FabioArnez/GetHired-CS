import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(values):
    return sum(1 for before, after in zip(values, values[1:]) if after < before)


def check(values):
    head = m.from_list(list(values))
    got = m.count_drops(head)
    want = brute(values)
    assert got == want, f"count_drops(from_list({values})) returned {got!r}, expected {want!r}"
    left = m.to_list(head)
    assert left == list(values), f"count_drops must only read the list: {values} became {left}"


def test_examples():
    check([5, 3, 4, 1])
    check([1, 2, 2, 7])


def test_equal_neighbours_are_not_a_drop():
    check([4, 4, 4])
    check([6, 6, 5, 5])


def test_short_lists():
    # the empty list and one node never enter the loop; two nodes do
    check([])
    check([9])
    check([9, 2])
    check([2, 9])


def test_every_step_is_a_drop():
    check([5, 4, 3, 2, 1])
    check([0, -1, -7])


def test_the_last_pair_counts():
    check([1, 2, 3, 0])
    check([3, 0, 1, 2])


def test_random_against_a_python_list():
    rng = random.Random(11)
    for _ in range(300):
        values = [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]
        check(values + [rng.randint(-5, 5), rng.randint(-5, 5)])  # at least two nodes, so the loop is entered


def test_long_list_in_one_walk():
    n = 100_000
    values = [(7 * i) % 10 for i in range(n)]
    got = m.count_drops(m.from_list(values))
    want = brute(values)
    assert got == want, f"count_drops on a list of {n} nodes returned {got!r}, expected {want!r}"
