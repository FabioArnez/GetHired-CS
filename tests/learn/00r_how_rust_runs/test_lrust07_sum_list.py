import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(values):
    got, want = m.list_total(m.from_list(values)), sum(values)
    shown = str(values) if len(values) <= 10 else f"a list of {len(values)} values"
    assert got == want, f"list_total of {shown} returned {got}, expected {want}"


def test_examples():
    check([4, 7, 1])


def test_one_node():
    check([5])


def test_the_sum_needs_more_than_32_bits():
    check([2_000_000_000, 2_000_000_000])
    check([-2_000_000_000] * 5)


def test_random():
    rng = random.Random(3)
    for _ in range(100):
        check([rng.randint(1, 2**31 - 1) for _ in range(rng.randint(1, 8))])


def test_a_long_list():
    check([2**31 - 1] * 100_000)
