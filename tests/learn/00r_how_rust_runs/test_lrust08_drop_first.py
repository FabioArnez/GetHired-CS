import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(values, k):
    got = m.to_list(m.drop_first(m.from_list(values), k))
    assert got == values[k:], f"drop_first of the list {values} with k = {k} gives {got}, expected {values[k:]}"


def test_examples():
    check([5, 6, 7, 8], 2)
    check([5, 6], 0)


def test_k_larger_than_the_list():
    check([5, 6], 9)
    check([5, 6], 10**9)


def test_exactly_all_nodes():
    check([1, 2, 3], 3)


def test_the_empty_list():
    check([], 3)


def test_random():
    rng = random.Random(8)
    for _ in range(100):
        check([rng.randint(-9, 9) for _ in range(rng.randint(0, 8))], rng.randint(0, 9))
