import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(s):
    """The longest length L for which some stretch of length L starts again further to the right."""
    n = len(s)
    for length in range(n - 1, 0, -1):
        for i in range(n - length):
            if s.find(s[i : i + length], i + 1) != -1:
                return length
    return 0


def check(s):
    got = m.longest_repeat(s)
    want = brute(s)
    assert got == want, f"longest_repeat({s!r}) returned {got!r}, expected {want!r}"


def test_examples():
    check("banana")
    check("abcabcx")
    check("aaaa")
    check("abcd")


def test_empty_and_short():
    assert m.longest_repeat("") == 0, "the empty string: expected 0"
    check("a")
    check("aa")
    check("ab")


def test_a_letter_does_not_repeat_with_itself():
    # every position matches itself: that is not a second occurrence
    check("xyz")
    check("q")


def test_the_occurrences_may_overlap():
    check("aaa")
    check("ababa")
    check("zzzzzz")


def test_the_repeat_can_be_anywhere():
    check("xabcyabc")
    check("abcxabcy")
    check("mississippi")
    check("abcdeabxcde")


def test_random_against_brute_force():
    rng = random.Random(9)
    for _ in range(400):
        letters = "ab" if rng.random() < 0.5 else "abc"
        check("".join(rng.choice(letters) for _ in range(rng.randint(0, 12))))


def test_long_strings():
    n = 600
    for length in range(n - 9, n + 1) if langs.compiled() else [n]:  # ten strings: one is over in no time
        got = m.longest_repeat("a" * length)
        assert got == length - 1, f"{length} equal letters: got {got!r}, expected {length - 1}"
    rng = random.Random(2)
    s = "".join(rng.choice("abcd") for _ in range(n))
    check(s)
