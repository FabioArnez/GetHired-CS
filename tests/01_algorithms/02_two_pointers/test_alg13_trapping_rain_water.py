import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(h):
    return sum(min(max(h[: i + 1]), max(h[i:])) - h[i] for i in range(len(h)))


def check(h):
    got = m.trap(list(h))
    want = brute_force(h)
    assert got == want, f"trap({h}) = {got}, expected {want}"


def test_examples():
    assert m.trap([3, 0, 2, 0, 4]) == 7
    assert m.trap([1, 0, 3, 1, 0, 2]) == 4
    assert m.trap([5, 4, 3]) == 0
    assert m.trap([]) == 0


def test_tiny_inputs():
    assert m.trap([4]) == 0
    assert m.trap([4, 1]) == 0, "two bars cannot hold water"
    assert m.trap([2, 0, 2]) == 2
    assert m.trap([0, 0, 0]) == 0


def test_shapes():
    check([1, 2, 3, 4])  # increasing: nothing
    check([4, 3, 2, 1])  # decreasing: nothing
    check([5, 1, 1, 1, 5])  # flat basin
    check([3, 0, 0, 5, 0, 0, 3])  # two basins with different walls
    check([2, 1, 2, 1, 2, 1, 2])
    check([0, 4, 0, 0, 1, 0, 6, 0])  # inner low bar under a higher water level


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(400):
        check([rng.randint(0, 8) for _ in range(rng.randint(0, 16))])


def test_large_input_is_linear():
    rng = random.Random(2)
    n = 20_000
    h = [rng.randint(0, 1000) for _ in range(n)]
    h[0] = h[-1] = 5000  # tall walls at both ends: every inner cell fills to 5000
    start = time.perf_counter()
    got = m.trap(h)
    elapsed = time.perf_counter() - start
    assert got == sum(5000 - x for x in h[1:-1]), f"got {got}"
    assert elapsed < 0.5, f"took {elapsed:.2f} s for n = {n}; O(n) solutions take ~5 ms"
