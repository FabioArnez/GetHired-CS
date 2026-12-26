import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

CODES = [str(k) for k in range(1, 27)]  # "1", "2", ..., "26"


def brute(s):
    """Try every code as the first piece and recurse on the rest (exponential; short strings only)."""
    if s == "":
        return 1
    return sum(brute(s[len(code) :]) for code in CODES if s.startswith(code))


def reference(s):
    """Memo table over SUFFIXES, filled from the right: ways[i] = number of cuts of s[i:]."""
    n = len(s)
    ways = [0] * (n + 1)
    ways[n] = 1
    for i in range(n - 1, -1, -1):
        ways[i] = sum(ways[i + len(code)] for code in CODES if s.startswith(code, i))
    return ways[0]


def describe(x):
    """Huge counts would flood the message: show their size and last digits instead."""
    if isinstance(x, int) and abs(x) > 10**30:
        return f"<a {x.bit_length()}-bit number ending in ...{x % 10**9:09d}>"
    return repr(x)


def check(s, want=None):
    if want is None:
        want = brute(s)
    got = m.num_decodings(s)
    shown = repr(s) if len(s) <= 40 else f"<{len(s)} digits>"
    assert got == want, f"num_decodings({shown}) = {describe(got)}, expected {describe(want)}"


def test_examples():
    check("17", 2)
    check("125", 3)
    check("2611", 4)
    check("2101", 1)
    check("06", 0)
    check("30", 0)


def test_single_digits():
    check("0", 0)
    for d in "123456789":
        check(d, 1)


def test_zeros():
    check("10", 1)
    check("20", 1)
    check("100", 0)  # the second 0 has nothing to glue to
    check("230", 0)  # "30" is not a code
    check("2101", 1)
    check("1001", 0)
    check("110", 1)  # "1" "10"; "11" "0" fails
    check("2020", 1)
    check("01", 0)


def test_all_two_digit_strings():
    for k in range(100):
        check(f"{k:02d}")


def test_random_against_brute_force():
    rng = random.Random(91)
    digits = "0123456789"
    weights = [3, 4, 4, 1, 1, 1, 1, 1, 1, 1]  # mostly 0, 1 and 2: where the edge cases live
    for _ in range(400):
        s = "".join(rng.choices(digits, weights=weights, k=rng.randint(1, 14)))
        check(s)


def test_answers_up_to_64_bits():
    for s in ("1" * 90, "12" * 44, "26" * 45, "1" * 40 + "30" + "1" * 40):  # the first is the Fibonacci number F(91)
        check(s, reference(s))


@pytest.mark.not_for("cpp", "rust", reason="the answers have thousands of digits")
def test_long_strings_need_linear_dp():
    # Plain recursion explores ~phi^n cuts here, and a memoized recursion is 10^4 calls deep.
    rng = random.Random(92)
    built = "".join(rng.choice(CODES) for _ in range(6000))[:10_000]  # glued codes: answer > 0
    cases = [
        built,
        "1" * 10_000,  # the Fibonacci number F(10001)
        "26" * 5_000,
        "12" * 2_500 + "30" + "12" * 2_495,  # one dead spot in the middle: the answer is 0
        "".join(rng.choices("0123456789", weights=[1, 4, 4, 1, 1, 1, 1, 1, 1, 1], k=10_000)),
    ]
    for s in cases:
        try:
            check(s, reference(s))
        except RecursionError:
            pytest.fail(
                f"RecursionError on {len(s)} digits: a top-down recursion this deep exceeds Python's "
                "limit. Convert it to a bottom-up loop over the prefixes."
            )
