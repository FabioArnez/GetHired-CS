import random
import time
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


def covers(window, t):
    have = Counter(window)
    return all(have[c] >= n for c, n in Counter(t).items())


def brute_force_length(s, t):
    """Length of the shortest covering window, or None if there is none."""
    best = None
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if covers(s[i:j], t) and (best is None or j - i < best):
                best = j - i
    return best


def check(s, t):
    got = m.min_window(s, t)
    want_len = brute_force_length(s, t)
    if want_len is None:
        assert got == "", f"min_window({s!r}, {t!r}) = {got!r}, expected '' (no window covers t)"
        return
    assert isinstance(got, str) and got in s, f"min_window({s!r}, {t!r}) = {got!r} is not a substring of s"
    assert covers(got, t), f"min_window({s!r}, {t!r}) = {got!r} does not contain every character of t"
    assert len(got) == want_len, (
        f"min_window({s!r}, {t!r}) = {got!r} has length {len(got)}, but the shortest window has length {want_len}"
    )


def test_examples():
    assert m.min_window("ADOBECODEBANC", "ABC") == "BANC"
    assert m.min_window("a", "a") == "a"
    assert m.min_window("a", "aa") == ""
    assert m.min_window("xAbyaB", "ab") == "bya"
    assert m.min_window("baab", "aab") in ("baa", "aab")


def test_no_window():
    check("", "a")
    check("abc", "d")
    check("ab", "abc")  # t longer than s
    check("abc", "aa")  # multiplicity matters


def test_multiplicity_and_case():
    check("aa", "aa")
    check("abcabdebac", "aab")
    check("AaBbAb", "Ab")


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(250):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 12)))
        t = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 4)))
        check(s, t)


def test_large_input_is_linear_time():
    # Doubling sizes: restarting the scan at every left edge is O(n^2) and exceeds the 1 s budget
    # after a few doublings; the sliding window handles all sizes in a few ms.
    start = time.perf_counter()
    for n in (500, 1_000, 2_000, 4_000, 8_000, 16_000):
        got = m.min_window("ab" * n + "c", "abc")
        assert got == "abc", f'min_window("ab" * {n} + "c", "abc") = {got[:20]!r}, expected "abc"'
        got = m.min_window("x" * n + "y" + "x" * n + "z", "zy")
        assert got == "y" + "x" * n + "z", f"n = {n}: the only window runs from the 'y' to the 'z'"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"too slow: {elapsed:.2f} s spent by strings of length ~{2 * n}: expected O(len(s) + len(t))"
    assert m.min_window("x" * 20_000, "xy") == "", "no 'y' in s: expected ''"
