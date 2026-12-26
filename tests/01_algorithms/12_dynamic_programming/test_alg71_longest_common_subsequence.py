import itertools
import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def is_subsequence(s, t):
    it = iter(t)
    return all(ch in it for ch in s)  # `in` consumes the iterator up to the match


def brute(a, b):
    """Longest subsequence of the shorter string that is also a subsequence of the other."""
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    for k in range(len(short), 0, -1):
        if any(is_subsequence(c, long_) for c in itertools.combinations(short, k)):
            return k
    return 0


def check(a, b, want=None):
    if want is None:
        want = brute(a, b)
    got = m.lcs_length(a, b)
    assert got == want, f"lcs_length({a!r}, {b!r}) = {got}, expected {want}"


def test_examples():
    check("dynamic", "dramatic", 5)
    check("robotics", "biotic", 5)
    check("banana", "atana", 4)
    check("abc", "def", 0)
    check("", "abc", 0)


def test_empty_and_identical():
    check("", "", 0)
    check("abc", "", 0)
    check("abcd", "abcd", 4)
    check("a", "a", 1)


def test_symmetric():
    rng = random.Random(13)
    for _ in range(50):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        x, y = m.lcs_length(a, b), m.lcs_length(b, a)
        assert x == y, f"lcs_length({a!r}, {b!r}) = {x} but lcs_length({b!r}, {a!r}) = {y}"


def test_random_against_brute_force():
    rng = random.Random(14)
    for _ in range(200):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 10)))
        check(a, b)


def interleave(core, noise, rng):
    """Insert noise characters at random places in `core` (core's order is kept)."""
    out = list(core)
    for ch in noise:
        out.insert(rng.randint(0, len(out)), ch)
    return "".join(out)


def test_planted_common_subsequence():
    # a and b both contain `core` as a subsequence; their other letters never appear in the other
    # string, so the LCS is exactly len(core). Exponential solutions do not finish here.
    rng = random.Random(15)
    size = 1 if langs.compiled() else 2  # the C++ and Rust time check would refuse a slow but right cache
    core = "".join(rng.choice("abc") for _ in range(125 * size))
    a = interleave(core, [rng.choice("xyz") for _ in range(60 * size)], rng)
    b = interleave(core, [rng.choice("uvw") for _ in range(60 * size)], rng)
    check(a, b, len(core))
