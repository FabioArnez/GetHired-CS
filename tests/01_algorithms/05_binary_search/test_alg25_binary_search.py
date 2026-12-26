import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, target):
    got = m.search(list(nums), target)
    want = nums.index(target) if target in nums else -1
    assert got == want, f"search({nums}, {target}) = {got}, expected {want}"


def test_examples():
    assert m.search([-1, 0, 3, 5, 9, 12], 9) == 4
    assert m.search([-1, 0, 3, 5, 9, 12], 2) == -1
    assert m.search([], 7) == -1
    assert m.search([7], 7) == 0


def test_single_and_two_elements():
    check([7], 3)
    check([7], 10)
    for target in [0, 1, 2, 3, 4]:
        check([1, 3], target)


def test_first_last_and_outside():
    nums = [2, 4, 6, 8, 10, 12, 14]
    for target in [2, 14, 1, 15, -100, 100]:
        check(nums, target)


def test_every_position_and_every_gap():
    rng = random.Random(1)
    for n in range(0, 20):
        nums = sorted(rng.sample(range(-50, 50), n))
        for target in range(-52, 52):
            check(nums, target)


def test_large_input_is_logarithmic():
    n = 500_000
    nums = list(range(0, 2 * n, 2))  # even numbers 0 .. 2n - 2
    rng = random.Random(2)
    queries = [rng.randrange(-5, 2 * n + 5) for _ in range(3_000)]
    start = time.perf_counter()
    for k, q in enumerate(queries):
        got = m.search(nums, q)
        want = q // 2 if 0 <= q < 2 * n and q % 2 == 0 else -1
        assert got == want, f"search(even numbers 0..{2 * n - 2}, {q}) = {got}, expected {want}"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(
                f"too slow: {k + 1} of {len(queries)} searches on n = {n} took over 1 s; expected O(log n) each"
            )
