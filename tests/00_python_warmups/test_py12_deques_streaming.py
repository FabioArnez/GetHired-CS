import math
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def test_moving_average_example():
    ma = m.MovingAverage(2)
    for val, want in [(4, 4.0), (8, 6.0), (3, 5.5), (-1, 1.0)]:
        got = ma.next(val)
        assert math.isclose(got, want), f"next({val}) = {got}, expected {want}"


def test_moving_average_size_one_and_warmup():
    ma = m.MovingAverage(1)
    assert [ma.next(v) for v in (5, -2, 7)] == [5.0, -2.0, 7.0]
    ma = m.MovingAverage(100)
    got = [ma.next(v) for v in (1, 2, 3)]
    assert all(math.isclose(a, b) for a, b in zip(got, [1.0, 1.5, 2.0])), (
        f"while fewer than size values have arrived, average what you have: got {got}"
    )


def test_instances_are_independent():
    a, b = m.MovingAverage(3), m.MovingAverage(3)
    a.next(100)
    assert b.next(1) == 1.0, "two MovingAverage objects must not share state (class attribute bug?)"
    r1, r2 = m.RecentCounter(), m.RecentCounter()
    r1.ping(1)
    assert r2.ping(2) == 1, "two RecentCounter objects must not share state"


def test_moving_average_random():
    rng = random.Random(1)
    for _ in range(50):
        size = rng.randint(1, 6)
        ma = m.MovingAverage(size)
        seen = []
        for _ in range(30):
            v = rng.uniform(-10, 10)
            seen.append(v)
            want = sum(seen[-size:]) / len(seen[-size:])
            got = ma.next(v)
            assert math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-9), (
                f"size={size}, stream={seen}: got {got}, expected {want}"
            )


def test_recent_counter_example():
    rc = m.RecentCounter()
    for t, want in [(10, 1), (2000, 2), (3010, 3), (3011, 3), (6500, 1)]:
        got = rc.ping(t)
        assert got == want, f"ping({t}) = {got}, expected {want} (window is [t - 3000, t], inclusive)"


def test_recent_counter_random():
    rng = random.Random(2)
    rc = m.RecentCounter()
    times, t = [], 0
    for _ in range(2000):
        t += rng.randint(1, 900)
        times.append(t)
        want = sum(1 for s in times if s >= t - 3000)
        got = rc.ping(t)
        assert got == want, f"ping({t}) = {got}, expected {want}"


def test_moving_average_is_constant_time():
    size, n = 10_000, 100_000
    ma = m.MovingAverage(size)
    start = time.perf_counter()
    last = [ma.next(i % 7) for i in range(n)][-1]
    elapsed = time.perf_counter() - start
    want = sum(i % 7 for i in range(n - size, n)) / size
    assert math.isclose(last, want), f"final average {last}, expected {want}"
    assert elapsed < 0.5, (
        f"{n} calls with size {size} took {elapsed:.2f} s; O(1) per call takes ~0.05 s. Are you re-summing the window?"
    )
