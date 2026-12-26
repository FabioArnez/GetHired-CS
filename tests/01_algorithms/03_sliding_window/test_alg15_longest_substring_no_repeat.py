import random
import time

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(s):
    best = 0
    for i in range(len(s)):
        seen = set()
        for j in range(i, len(s)):
            if s[j] in seen:
                break
            seen.add(s[j])
            best = max(best, j - i + 1)
    return best


def check(s):
    got = m.length_of_longest_substring(s)
    want = brute_force(s)
    assert got == want, f"length_of_longest_substring({s!r}) = {got}, expected {want}"


def test_examples():
    assert m.length_of_longest_substring("abcabcbb") == 3
    assert m.length_of_longest_substring("bbbbb") == 1
    assert m.length_of_longest_substring("pwwkew") == 3
    assert m.length_of_longest_substring("") == 0


def test_single_characters_and_spaces():
    check("a")
    check(" ")
    check("a b")  # the space is a character like any other


def test_left_edge_never_moves_backwards():
    # At the final "a", the earlier "a" (index 0) is already outside the window [2, 3].
    got = m.length_of_longest_substring("abba")
    assert got == 2, f'length_of_longest_substring("abba") = {got}, expected 2 (did left move backwards?)'
    check("tmmzuxt")
    check("dvdf")


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 20)
        alphabet = "abcdef"[: rng.randint(1, 6)]
        check("".join(rng.choice(alphabet) for _ in range(n)))


@pytest.mark.not_for("cpp", reason="a C++ char is one byte, and the test needs thousands of different characters")
def test_large_input_is_linear_time():
    # Doubling sizes of all-distinct strings: checking every start position is O(n^2) and exceeds the
    # 1 s budget after a few doublings; the sliding window handles all sizes in a few ms.
    start = time.perf_counter()
    for n in (1_000, 2_000, 4_000, 8_000, 16_000):
        s = "".join(chr(0x4E00 + i) for i in range(n))
        got = m.length_of_longest_substring(s)
        assert got == n, f"{n} distinct characters: got {got}, expected {n}"
        got2 = m.length_of_longest_substring("ab" + s + "b")  # best window: "ab" + s; the final "b" repeats
        assert got2 == n + 2, f'"ab" + <{n} distinct characters> + "b": got {got2}, expected {n + 2}'
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"{elapsed:.2f} s spent by n = {n}: expected O(n)"
