import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def reference(nums):
    """Sort-and-scan, O(n log n)."""
    vals = sorted(set(nums))
    best = run = 0
    for i, v in enumerate(vals):
        run = run + 1 if i and vals[i - 1] == v - 1 else 1
        best = max(best, run)
    return best


def check(nums):
    got = m.longest_consecutive(list(nums))
    want = reference(nums)
    assert got == want, f"longest_consecutive({nums}) = {got}, expected {want}"


def test_examples():
    assert m.longest_consecutive([9, 1, -1, 8, 0, 7, 3]) == 3
    assert m.longest_consecutive([5, 5, 6, 6, 7]) == 3
    assert m.longest_consecutive([10, 30, 20]) == 1
    assert m.longest_consecutive([]) == 0


def test_small_cases():
    check([42])
    check([2, 2, 2])
    check([-3, -2, -1, 0, 1, 2])
    check([4, 2, 3, 1, 100, 101])
    check([-(10**9), 10**9, 10**9 - 1])


def test_random_against_sorting():
    rng = random.Random(1)
    for _ in range(300):
        check([rng.randint(-15, 15) for _ in range(rng.randint(0, 20))])


def test_one_long_run_is_linear():
    n = 20_000
    nums = list(range(n))
    random.Random(2).shuffle(nums)
    start = time.perf_counter()
    got = m.longest_consecutive(nums)
    elapsed = time.perf_counter() - start
    assert got == n
    assert elapsed < 0.5, (
        f"too slow: {elapsed:.2f} s on one shuffled run of {n} values. Do you walk up from every value, "
        "or only from values v where v - 1 is absent?"
    )


def test_many_copies_of_a_run_start_is_linear():
    n = 10_000
    nums = [0] * n + list(range(n))
    start = time.perf_counter()
    got = m.longest_consecutive(nums)
    elapsed = time.perf_counter() - start
    assert got == n
    assert elapsed < 0.5, (
        f"took {elapsed:.2f} s: 0 appears {n + 1} times. Iterate over the set of values, not the list, "
        "so the same run is not walked again for every copy of its start."
    )
