import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(n):
    got = m.to_binary(n)
    want = format(n, "b")
    assert got == want, f"to_binary({n}) returned {got!r}, expected {want!r}"


def test_examples():
    check(0)
    check(1)
    check(6)
    check(13)


def test_returns_a_string():
    got = m.to_binary(5)
    assert isinstance(got, str), f"to_binary(5) returned {got!r}, expected the string '101'"


def test_both_base_cases():
    check(0)
    check(1)


def test_the_last_digit_goes_on_the_right():
    # 6 is "110": the digit found first (6 % 2 = 0) is the LAST digit of the answer
    check(2)
    check(6)
    check(11)


def test_no_leading_zeros():
    for n in (2, 3, 4, 8, 1024):
        got = m.to_binary(n)
        assert not got.startswith("0"), f"to_binary({n}) returned {got!r}: a leading zero does not belong there"
        check(n)


def test_all_small_numbers():
    for n in range(2, 300):
        check(n)


def test_random_numbers():
    rng = random.Random(8)
    for _ in range(300):
        check(rng.randint(0, 10**12))


def test_a_huge_number_needs_few_frames():
    check(10**18)
    check(2**59 - 1)
