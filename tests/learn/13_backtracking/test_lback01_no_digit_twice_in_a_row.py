import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(n, digits):
    """Build every code of length n and keep the ones in which no digit follows itself."""
    keep = []
    for code in itertools.product(range(1, digits + 1), repeat=n):
        if all(code[k] != code[k + 1] for k in range(n - 1)):
            keep.append(list(code))
    return keep


def check(n, digits):
    got = m.codes(n, digits)
    want = brute(n, digits)
    assert isinstance(got, list) and all(isinstance(code, list) for code in got), (
        f"codes({n}, {digits}) must return a list of lists, got {got!r}"
    )
    assert sorted(got) == sorted(want), f"codes({n}, {digits}) returned {got!r}, expected (in any order) {want!r}"


def test_examples():
    check(2, 3)
    check(3, 2)
    check(1, 3)
    check(2, 1)
    check(0, 3)


def test_a_digit_may_come_back_later():
    got = m.codes(3, 3)
    assert [1, 2, 1] in got, f"codes(3, 3) must contain [1, 2, 1] (the 1 comes back, but not directly), got {got!r}"
    assert [1, 1, 2] not in got, f"codes(3, 3) must not contain [1, 1, 2], got {got!r}"


def test_one_digit_only():
    check(1, 1)
    check(2, 1)
    check(3, 1)


def test_empty_code():
    check(0, 1)
    check(0, 4)
    check(1, 2)


def test_every_code_is_a_list_of_its_own():
    got = m.codes(2, 3)
    assert got, "codes(2, 3) returned no codes, expected 6"
    assert all(len(code) == 2 for code in got), (
        f"codes(2, 3) returned {got!r}: every code must have 2 digits. If they are all empty, the search "
        "recorded `path` itself where it should record a copy"
    )
    got[0].append(9)
    assert all(9 not in code for code in got[1:]), (
        "changing one returned code changed another one: the codes share one list object, record a copy of the path"
    )


def test_random_against_build_all_and_filter():
    rng = random.Random(41)
    for _ in range(60):
        check(rng.randint(0, 6), rng.randint(1, 4))


def test_long_codes():
    for n, digits in ((10, 3), (12, 2), (8, 4)):
        got = m.codes(n, digits)
        want = digits * (digits - 1) ** (n - 1)
        assert len(got) == want, f"codes({n}, {digits}) returned {len(got)} codes, expected {want}"
        assert len({tuple(code) for code in got}) == want, f"codes({n}, {digits}) returned some code twice"
        for code in got:
            ok = len(code) == n and all(1 <= d <= digits for d in code) and all(a != b for a, b in zip(code, code[1:]))
            assert ok, f"codes({n}, {digits}) returned {code!r}, which is not a code of {n} digits without a repeat in a row"
