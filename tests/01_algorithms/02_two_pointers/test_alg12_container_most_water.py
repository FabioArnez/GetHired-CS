import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(h):
    return max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h)))


def check(h):
    got = m.max_area(list(h))
    want = brute_force(h)
    assert got == want, f"max_area({h}) = {got}, expected {want}"


def test_examples():
    assert m.max_area([2, 5, 1, 3, 4]) == 12
    assert m.max_area([4, 4]) == 4
    assert m.max_area([1, 2, 3, 4, 5]) == 6
    assert m.max_area([0, 0, 0]) == 0


def test_moving_the_taller_side_is_wrong():
    assert m.max_area([2, 9, 9, 3]) == 9, "the best pair is the two 9s: move the SHORTER pointer"
    check([1, 1000, 1000, 1])


def test_small_cases():
    check([0, 7])
    check([7, 0, 7])
    check([5, 4, 3, 2, 1])
    check([3, 1, 2, 4, 5])
    check([6, 6, 6, 6, 6])


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        check([rng.randint(0, 12) for _ in range(rng.randint(2, 15))])


def test_large_input_is_linear():
    rng = random.Random(2)
    n = 20_000 if langs.compiled() else 10_000
    h = [rng.randint(0, 10_000) for _ in range(n)]
    h[137], h[n - 400] = 20_000, 20_000  # two very tall lines far apart dominate
    start = time.perf_counter()
    got = m.max_area(h)
    elapsed = time.perf_counter() - start
    assert got == (n - 400 - 137) * 20_000, f"got {got}"
    assert elapsed < 0.5, f"took {elapsed:.2f} s for n = {n}; the two-pointer walk takes ~3 ms"
