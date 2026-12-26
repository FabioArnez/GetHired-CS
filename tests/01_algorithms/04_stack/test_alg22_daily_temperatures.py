import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(temps):
    wait = [0] * len(temps)
    for i in range(len(temps)):
        for j in range(i + 1, len(temps)):
            if temps[j] > temps[i]:
                wait[i] = j - i
                break
    return wait


def check(temps):
    got = m.daily_temperatures(list(temps))
    want = brute_force(temps)
    assert got == want, f"daily_temperatures({temps}) = {got}, expected {want}"


def test_examples():
    assert m.daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
    assert m.daily_temperatures([30, 40, 50, 60]) == [1, 1, 1, 0]
    assert m.daily_temperatures([50, 50, 50]) == [0, 0, 0]
    assert m.daily_temperatures([]) == []


def test_small_cases():
    check([70])
    check([80, 70])
    check([70, 80])
    check([60, 60, 61])  # equal is not warmer: both 60s wait for the 61
    check([100, 30, 30, 30, 99])


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 30)
        check([rng.randint(30, 40) for _ in range(n)])


def test_large_input_is_linear_time():
    # Equal is not warmer, so every day waits for the single hot day at the end. Scanning forward from
    # each day is O(n^2) and exceeds the 1 s budget after a few doublings; the stack is O(n).
    start = time.perf_counter()
    for n in (1_000, 2_000, 4_000, 8_000, 16_000, 32_000):
        got = m.daily_temperatures([50] * n + [51])
        want = [n - i for i in range(n)] + [0]
        assert got == want, f"[50] * {n} + [51]: expected wait[i] = {n} - i (and 0 for the last day)"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"too slow: {elapsed:.2f} s spent by n = {n + 1}: expected O(n) with a monotonic stack"
