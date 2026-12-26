import random
from collections import deque
from functools import lru_cache

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def bfs_distance(a, b):
    """Breadth-first search over strings, one edit per edge: the definition, applied literally."""
    alphabet = sorted(set(a) | set(b))  # an optimal edit never introduces other symbols
    seen, queue = {a: 0}, deque([a])
    while queue:
        s = queue.popleft()
        if s == b:
            return seen[s]
        nxt = set()
        for i in range(len(s) + 1):
            for ch in alphabet:
                nxt.add(s[:i] + ch + s[i:])  # insert
        for i in range(len(s)):
            nxt.add(s[:i] + s[i + 1 :])  # delete
            for ch in alphabet:
                nxt.add(s[:i] + ch + s[i + 1 :])  # substitute
        for t in nxt:
            if t not in seen and len(t) <= max(len(a), len(b)) + 1:
                seen[t] = seen[s] + 1
                queue.append(t)
    raise AssertionError("unreachable")


def memo_distance(a, b):
    """Top-down formulation over suffixes (a different indexing from the usual table)."""

    @lru_cache(maxsize=None)
    def d(i, j):
        if i == len(a):
            return len(b) - j
        if j == len(b):
            return len(a) - i
        if a[i] == b[j]:
            return d(i + 1, j + 1)
        return 1 + min(d(i + 1, j + 1), d(i + 1, j), d(i, j + 1))

    return d(0, 0)


def check(a, b, want):
    got = m.edit_distance(a, b)
    assert got == want, f"edit_distance({a!r}, {b!r}) = {got}, expected {want}"


def test_examples():
    check("kitten", "sitting", 3)
    check("world", "word", 1)
    check("", "abc", 3)


def test_base_cases():
    check("", "", 0)
    check("abc", "", 3)
    check("same", "same", 0)
    check("a", "b", 1)


def test_random_against_bfs():
    rng = random.Random(19)
    for _ in range(120):
        a = "".join(rng.choice("ab") for _ in range(rng.randint(0, 4)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
        check(a, b, bfs_distance(a, b))


def test_metric_properties():
    rng = random.Random(20)
    words = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 8))) for _ in range(12)]
    for x in words:
        for y in words:
            dxy, dyx = m.edit_distance(x, y), m.edit_distance(y, x)
            assert dxy == dyx, f"not symmetric: d({x!r}, {y!r}) = {dxy} but d({y!r}, {x!r}) = {dyx}"
            assert abs(len(x) - len(y)) <= dxy <= max(len(x), len(y)), (
                f"d({x!r}, {y!r}) = {dxy} must lie between |len difference| and the longer length"
            )
            assert (dxy == 0) == (x == y), f"d({x!r}, {y!r}) = {dxy}: zero exactly when the strings are equal"
            for z in words[:4]:
                assert dxy <= m.edit_distance(x, z) + m.edit_distance(z, y), "triangle inequality violated"


@pytest.mark.not_for("cpp", "rust", reason="their function takes two strings, not any two sequences")
def test_word_error_rate_on_word_lists():
    check(["the", "cat", "sat"], ["the", "cat", "sat", "down"], 1)
    ref = "the drone lands on the red pad".split()
    hyp = "a drone lands on red pad now".split()
    # substitute the->a, delete "the", insert "now"  ->  3 edits, WER = 3 / 7
    check(ref, hyp, 3)
    check(ref, ref, 0)
    check(ref, [], len(ref))


def test_medium_strings_against_memo():
    rng = random.Random(21)
    for _ in range(3):
        a = "".join(rng.choice("abcd") for _ in range(rng.randint(150, 250)))
        b = "".join(rng.choice("abcd") for _ in range(rng.randint(150, 250)))
        check(a, b, memo_distance(a, b))
