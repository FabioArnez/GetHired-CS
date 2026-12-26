import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(rows):
    got = [list(r) for r in rows]
    m.add_row_totals(got)
    want = [r + [sum(r)] for r in rows]
    assert got == want, f"after add_row_totals(rows) with rows = {rows}, rows is {got}, expected {want}"


def test_examples():
    check([[1, 2], [5], []])


def test_negative_numbers():
    check([[-1, -2, 3], [4, -4]])


def test_one_empty_row():
    check([[]])


def test_random():
    rng = random.Random(2)
    for _ in range(100):
        check([[rng.randint(-9, 9) for _ in range(rng.randint(0, 5))] for _ in range(rng.randint(1, 5))])
