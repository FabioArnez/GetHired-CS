import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(results):
    want = [name for name, _ in sorted(results, key=lambda r: (-r[1], r[0]))]
    given = list(results)
    got = m.ranked(given)
    assert got == want, f"ranked({results}) returned {got!r}, expected {want}"


def test_examples():
    check([("mia", 7), ("ben", 9), ("ada", 7)])


def test_all_the_same_points():
    check([("c", 1), ("a", 1), ("b", 1)])


def test_negative_points():
    check([("a", -3), ("b", 0), ("c", -1)])


def test_random():
    rng = random.Random(6)
    for _ in range(100):
        names = rng.sample("abcdefghij", rng.randint(1, 10))
        check([(n, rng.randint(0, 3)) for n in names])
