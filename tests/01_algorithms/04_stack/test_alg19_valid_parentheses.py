import random

from gymlib.loader import load_for

m = load_for(__file__)

PAIRS = ["()", "[]", "{}"]


def reference(s):
    """Independent check: repeatedly delete adjacent matched pairs; valid iff nothing is left."""
    while True:
        shorter = s
        for p in PAIRS:
            shorter = shorter.replace(p, "")
        if shorter == s:
            return s == ""
        s = shorter


def random_valid(rng, n_pairs):
    if n_pairs == 0:
        return ""
    inside = rng.randint(0, n_pairs - 1)
    o, c = rng.choice(PAIRS)
    return o + random_valid(rng, inside) + c + random_valid(rng, n_pairs - 1 - inside)


def check(s):
    got = m.is_valid(s)
    want = reference(s)
    assert got == want, f"is_valid({s!r}) = {got}, expected {want}"


def test_examples():
    assert m.is_valid("()[]{}") is True
    assert m.is_valid("{[]}") is True
    assert m.is_valid("(]") is False
    assert m.is_valid("([)]") is False
    assert m.is_valid("((") is False
    assert m.is_valid("") is True


def test_closer_on_empty_stack():
    assert m.is_valid(")") is False, "a closer with nothing open must give False (not an IndexError)"
    assert m.is_valid("())") is False
    assert m.is_valid("]{") is False


def test_counts_match_but_not_nested():
    # Every type is balanced by count, yet the order is wrong.
    assert m.is_valid("([)]") is False
    assert m.is_valid(")(") is False
    assert m.is_valid("{(})") is False


def test_random_valid_and_mutated():
    rng = random.Random(1)
    for _ in range(300):
        s = random_valid(rng, rng.randint(0, 6))
        check(s)
        if s:  # a random single-character change is usually (not always) invalid
            i = rng.randrange(len(s))
            check(s[:i] + rng.choice("()[]{}") + s[i + 1 :])
            check(s[:i] + s[i + 1 :])  # drop one character: always invalid (odd length)


def test_random_strings():
    rng = random.Random(2)
    for _ in range(300):
        check("".join(rng.choice("()[]{}") for _ in range(rng.randint(0, 8))))


def test_deep_nesting():
    n = 50_000
    assert m.is_valid("(" * n + ")" * n) is True, "deep nesting (50 000 levels) should be valid"
    assert m.is_valid("([{" * n + "}])" * n) is True
    assert m.is_valid("(" * n + ")" * (n - 1)) is False
