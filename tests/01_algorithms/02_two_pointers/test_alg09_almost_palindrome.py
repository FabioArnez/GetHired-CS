import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(s):
    if s == s[::-1]:
        return True
    return any((t := s[:i] + s[i + 1 :]) == t[::-1] for i in range(len(s)))


def check(s):
    got = m.almost_palindrome(s)
    want = brute_force(s)
    assert got == want, f"almost_palindrome({s!r}) = {got}, expected {want}"


def test_examples():
    assert m.almost_palindrome("racecar") is True
    assert m.almost_palindrome("radkar") is True
    assert m.almost_palindrome("cbbcc") is True
    assert m.almost_palindrome("abcda") is False


def test_tiny_strings():
    for s in ["", "a", "ab", "aa", "aba", "abb"]:
        assert m.almost_palindrome(s) is True, f"almost_palindrome({s!r}) should be True"
    assert m.almost_palindrome("abc") is False


def test_must_try_both_sides():
    # At the first mismatch, only deleting the RIGHT character works:
    assert m.almost_palindrome("cbbcc") is True, "'cbbcc': delete index 3 (the right side of the mismatch)"
    # ... and here only deleting the LEFT character works:
    assert m.almost_palindrome("ccbbc") is True, "'ccbbc': delete index 1 (the left side of the mismatch)"
    check("abxcyba")  # neither side works: False
    # Both skips make the NEXT pair match, but only one leads to a palindrome, so a greedy
    # "skip the side whose next character matches" is not enough:
    assert m.almost_palindrome("xyyxy") is True, "'xyyxy': delete the last 'y' -> 'xyyx'"
    assert m.almost_palindrome("yxyyx") is True, "'yxyyx': delete the first 'y' -> 'xyyx'"


def test_one_deletion_only():
    assert m.almost_palindrome("abcxyba") is False
    assert m.almost_palindrome("abca") is True
    assert m.almost_palindrome("abcdca") is True  # delete the 'b'
    assert m.almost_palindrome("aXbbYa") is False, "needs two deletions"


def test_case_sensitive():
    assert m.almost_palindrome("Abca") is False, "'A' != 'a': characters are compared exactly"
    assert m.almost_palindrome("xAbA") is True, "delete 'x' -> 'AbA'"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(500):
        half = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        s = half + rng.choice(["", "a", "b"]) + half[::-1]
        chars = list(s)
        for _ in range(rng.randint(0, 2)):  # insert 0-2 random characters
            chars.insert(rng.randint(0, len(chars)), rng.choice("abcx"))
        check("".join(chars))


def test_long_string():
    n = 50_000
    assert m.almost_palindrome("a" * n + "b" + "a" * (n - 1)) is True
    assert m.almost_palindrome("a" * n + "bc" + "a" * n) is True
    assert m.almost_palindrome("a" * n + "bcd" + "a" * n) is False
