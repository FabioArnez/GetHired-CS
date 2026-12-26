import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

# The random strings are shorter for compiled answers. There, the 1500 equal characters already show an O(n^3) answer,
# while an O(n^2) table, which the problem allows, must not come near the limit of the speed check.
RANDOM_LENGTH = 800 if langs.compiled() else 2500


def is_palindrome(t):
    return t == t[::-1]


def brute(s):
    """Check every substring on its own, O(n^3). Returns (count, longest; earliest start on ties)."""
    count, best = 0, ""
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if is_palindrome(s[i:j]):
                count += 1
                if j - i > len(best):  # strict: an equally long one found later starts later
                    best = s[i:j]
    return count, best


def bounded_brute(s, k):
    """The same brute force restricted to substrings shorter than k: O(n * k^2).

    Only valid when s has no palindrome of length k or k + 1. Trimming one character from each
    end of a palindrome leaves a palindrome, so then no longer palindrome exists either.
    """
    for length in (k, k + 1):
        found = any(is_palindrome(s[i : i + length]) for i in range(len(s) - length + 1))
        assert not found, f"test bug: the string has a palindrome of length {length}; choose a larger k"
    count, best = 0, ""
    for i in range(len(s)):
        for j in range(i + 1, min(i + k, len(s) + 1)):
            if is_palindrome(s[i:j]):
                count += 1
                if j - i > len(best):
                    best = s[i:j]
    return count, best


def show(s):
    return repr(s) if len(s) <= 40 else f"<string of length {len(s)}>"


def check_count(s, want=None):
    if want is None:
        want = brute(s)[0]
    got = m.count_palindromes(s)
    assert got == want, f"count_palindromes({show(s)}) = {got}, expected {want}"


def check_longest(s, want=None):
    if want is None:
        want = brute(s)[1]
    got = m.longest_palindrome(s)
    assert isinstance(got, str), f"longest_palindrome({show(s)}) returned {got!r}, expected a string"
    assert got == want, (
        f"longest_palindrome({show(s)}) = {show(got)} (length {len(got)}), "
        f"expected {show(want)} (length {len(want)}, starting at index {s.find(want)})"
    )


def test_count_examples():
    check_count("abc", 3)
    check_count("aaa", 6)
    check_count("abba", 6)


def test_longest_examples():
    check_longest("xracecarz", "racecar")
    check_longest("cabbad", "abba")
    check_longest("abacdc", "aba")
    check_longest("abcd", "a")
    check_longest("", "")


def test_empty_and_single_character():
    check_count("", 0)
    check_count("z", 1)
    check_longest("z", "z")


def test_all_equal_characters():
    for n in range(1, 12):
        s = "q" * n
        check_count(s, n * (n + 1) // 2)  # every substring is a palindrome
        check_longest(s, s)


def test_even_length_centres():
    check_count("bb", 3)
    check_count("abbaabba", brute("abbaabba")[0])
    check_longest("xyzzyw", "yzzy")
    check_longest("aabbcc", "aa")  # three length-2 palindromes: the first one wins


def test_ties_return_the_earliest():
    check_longest("abacdcefe", "aba")
    check_longest("xyzwvvu", "vv")
    check_longest("madamracecar", "racecar")
    check_longest("racecarmadamx", "racecar")


def test_random_against_brute_force():
    rng = random.Random(90)
    for _ in range(300):
        alphabet = rng.choice(["ab", "abc", "abcd"])
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 18)))
        want_count, want_longest = brute(s)
        check_count(s, want_count)
        check_longest(s, want_longest)


def test_long_strings_need_quadratic_time():
    # Every substring of 1500 equal characters is a palindrome: centre expansion takes about
    # 10^6 steps, while checking each substring character by character takes about 3 * 10^8.
    s = "a" * 1500
    check_count(s, 1500 * 1501 // 2)
    check_longest(s, s)

    # A random 2500-character string has only short palindromes, so the bounded brute force
    # is a fast and exact reference. Visiting all ~3 * 10^6 substrings one by one is slow.
    rng = random.Random(91)
    s = "".join(rng.choice("ab") for _ in range(RANDOM_LENGTH))
    want_count, want_longest = bounded_brute(s, 64)
    check_count(s, want_count)
    check_longest(s, want_longest)


def seconds_per_python_step():
    """How long one step of a plain Python double loop takes on this machine, right now (best of 3)."""
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        x = 0
        for i in range(300):
            for j in range(1000):
                x += i < j
        best = min(best, time.perf_counter() - start)
    return best / 300_000


def timed(f, s):
    start = time.perf_counter()
    result = f(s)
    return result, time.perf_counter() - start


def test_cubic_time_is_too_slow():
    # Mostly 'a' with 5% 'b': nearly every pair of end characters matches, so filtering on
    # s[i] == s[j] skips little, yet the palindromes stay short (the longest has 115 characters).
    rng = random.Random(92)
    s = "".join("b" if rng.random() < 0.05 else "a" for _ in range(RANDOM_LENGTH))
    want_count, want_longest = bounded_brute(s, 128)

    # The limit scales with this machine's speed: 8 simple Python steps per substring. An O(n^2)
    # table needs about 3 (about 0.2 s on a recent laptop); checking each substring on its own
    # needs 14 or more, even with fast slices.
    substrings = len(s) * (len(s) + 1) // 2
    for name, f, want in [("count_palindromes", m.count_palindromes, want_count),
                          ("longest_palindrome", m.longest_palindrome, want_longest)]:
        limit = 8 * substrings * seconds_per_python_step()
        got, elapsed = timed(f, s)
        assert got == want, f"{name}(<string of length {len(s)}>) = {show(str(got))}, expected {show(str(want))}"
        if limit < elapsed < 2 * limit:  # a close call: measure once more, in case the machine was busy
            limit = max(limit, 8 * substrings * seconds_per_python_step())
            elapsed = min(elapsed, timed(f, s)[1])
        assert elapsed <= limit, (
            f"{name} took {elapsed:.2f} s on a {len(s)}-character string; the limit on this machine is "
            f"{limit:.2f} s. Checking every substring on its own is O(n^3), even with slices: aim for O(n^2) "
            f"(see the Aim section of the problem)."
        )
