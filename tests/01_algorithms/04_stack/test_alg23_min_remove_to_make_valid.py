import random
import time
from itertools import combinations

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def is_valid(s):
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def is_subsequence(small, big):
    it = iter(big)
    return all(ch in it for ch in small)


def min_removals_brute_force(s):
    """Try deleting 0, 1, 2, ... parentheses until the string is valid (small inputs only)."""
    parens = [i for i, ch in enumerate(s) if ch in "()"]
    for r in range(len(parens) + 1):
        for drop in combinations(parens, r):
            dropped = set(drop)
            if is_valid("".join(ch for i, ch in enumerate(s) if i not in dropped)):
                return r
    raise AssertionError("unreachable: deleting every parenthesis is always valid")


def min_removals_greedy(s):
    open_count = unmatched_close = 0
    for ch in s:
        if ch == "(":
            open_count += 1
        elif ch == ")":
            if open_count:
                open_count -= 1
            else:
                unmatched_close += 1
    return open_count + unmatched_close


def letters(x):
    return [ch for ch in x if ch not in "()"]


def check(s, want_removals=None):
    if want_removals is None:
        want_removals = min_removals_brute_force(s)
    got = m.min_remove_to_make_valid(s)
    assert isinstance(got, str), f"expected a str, got {type(got).__name__}"
    short = s if len(s) <= 60 else s[:60] + "..."
    assert is_valid(got), f"min_remove_to_make_valid({short!r}) = {got[:60]!r} is not balanced"
    assert is_subsequence(got, s), f"min_remove_to_make_valid({short!r}) = {got[:60]!r}: may only delete characters"
    assert letters(got) == letters(s), f"min_remove_to_make_valid({short!r}) = {got[:60]!r} deleted a letter"
    assert len(got) == len(s) - want_removals, (
        f"min_remove_to_make_valid({short!r}) removed {len(s) - len(got)} characters, "
        f"but {want_removals} is the minimum"
    )


def test_examples():
    assert m.min_remove_to_make_valid("ab(c)d)") in ("ab(c)d", "ab(cd)")
    assert m.min_remove_to_make_valid("x(y(z)") in ("xy(z)", "x(yz)")
    assert m.min_remove_to_make_valid("))((") == ""
    assert m.min_remove_to_make_valid("a)b(c)d(") == "ab(c)d"
    assert m.min_remove_to_make_valid("") == ""


def test_already_valid_or_no_parentheses():
    check("abc")
    check("(a)(b)")
    check("((x))")


def test_several_valid_answers_are_accepted():
    check("(a(b(c)d)")
    check("lee(t(c)o)de)")
    check(")(")
    check("(((")


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 10)
        check("".join(rng.choice("(()ab") for _ in range(n)))


def test_large_input_is_linear_time():
    sizes = (1_000, 2_000, 4_000, 8_000, 16_000, 32_000) + ((64_000,) if langs.compiled() else ())
    start = time.perf_counter()
    for n in sizes:
        inputs = [
            ")" + "(" * n + "a" + ")" * (n - 1) + "((",  # deep nesting, 4 removals
            "a)" * n + "(b" * n,  # 2n removals: every parenthesis must go
        ]
        for s in inputs:
            got = m.min_remove_to_make_valid(s)
            want_len = len(s) - min_removals_greedy(s)
            assert len(got) == want_len and is_valid(got), (
                f"large input {s[:12]!r}... (n = {n}): result has length {len(got)} (balanced: {is_valid(got)}), "
                f"expected a balanced string of length {want_len}"
            )
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, (
            f"{elapsed:.2f} s spent by strings of length ~{4 * n}: expected O(n) "
            "(avoid repeated string slicing and `i in some_list` checks)"
        )
