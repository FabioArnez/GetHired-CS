import random
import string

from gymlib.loader import load_for

m = load_for(__file__)


def test_examples():
    assert m.is_anagram("listen", "silent") is True
    assert m.is_anagram("aab", "abb") is False
    assert m.is_anagram("abc", "abcd") is False
    assert m.is_anagram("", "") is True


def test_length_mismatch_with_shared_prefix():
    assert m.is_anagram("abcd", "abc") is False, "different lengths are never anagrams"
    assert m.is_anagram("a", "") is False


def test_small_cases():
    assert m.is_anagram("a", "a") is True
    assert m.is_anagram("a", "b") is False
    assert m.is_anagram("zzyx", "xzyz") is True
    assert m.is_anagram("aabbcc", "abcabc") is True
    assert m.is_anagram("aabbcc", "aabbcd") is False


def test_random_permutations_and_mutations():
    rng = random.Random(1)
    for _ in range(300):
        s = "".join(rng.choice("abcdz") for _ in range(rng.randint(0, 12)))
        t = list(s)
        rng.shuffle(t)
        t = "".join(t)
        if rng.random() < 0.5 and s:
            i = rng.randrange(len(t))
            t = t[:i] + rng.choice(string.ascii_lowercase) + t[i + 1 :]
        want = sorted(s) == sorted(t)
        got = m.is_anagram(s, t)
        assert got == want, f"is_anagram({s!r}, {t!r}) = {got}, expected {want}"


def test_long_strings():
    s = "abcdefghijklmnopqrstuvwxyz" * 4000
    t = s[::-1]
    assert m.is_anagram(s, t) is True
    assert m.is_anagram(s, t[:-1] + "b") is False, "one letter swapped at the very end"
