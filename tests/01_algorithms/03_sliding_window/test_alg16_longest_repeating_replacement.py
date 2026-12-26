import random
import time
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(s, k):
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            window = s[i:j]
            if len(window) - max(Counter(window).values()) <= k:
                best = max(best, len(window))
    return best


def check(s, k):
    got = m.character_replacement(s, k)
    want = brute_force(s, k)
    assert got == want, f"character_replacement({s!r}, {k}) = {got}, expected {want}"


def test_examples():
    assert m.character_replacement("ABAB", 2) == 4
    assert m.character_replacement("AABABBA", 1) == 4
    assert m.character_replacement("ABCD", 0) == 1
    assert m.character_replacement("", 3) == 0


def test_edge_cases():
    check("A", 0)
    check("A", 1)
    check("AAAA", 0)
    check("ABBB", 0)  # k = 0: the longest run of one letter
    check("ABCDE", 5)  # k >= len(s): the whole string


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 14)
        alphabet = "ABCD"[: rng.randint(1, 4)]
        s = "".join(rng.choice(alphabet) for _ in range(n))
        check(s, rng.randint(0, n))


def test_large_input_is_linear_time():
    # Doubling sizes: an O(n^2) scan of all windows exceeds the 1 s budget after a few doublings.
    start = time.perf_counter()
    for n in (500, 1_000, 2_000, 4_000, 8_000, 16_000):
        s = "A" * n + "B" + "A" * n
        t = "AB" * n
        got = [m.character_replacement(s, 1), m.character_replacement(s, 0), m.character_replacement(t, 10)]
        want = [2 * n + 1, n, 21]
        assert got == want, f"n = {n}: got {got}, expected {want}"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"too slow: {elapsed:.2f} s spent by strings of length ~{2 * n}: expected O(n)"
