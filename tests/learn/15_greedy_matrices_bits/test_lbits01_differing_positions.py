import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def brute(a, b):
    """Write both numbers with the same number of binary digits and compare them digit by digit."""
    width = max(a.bit_length(), b.bit_length(), 1)
    row_a = format(a, f"0{width}b")
    row_b = format(b, f"0{width}b")
    return sum(x != y for x, y in zip(row_a, row_b))


def check(a, b):
    got = m.differing_positions(a, b)
    want = brute(a, b)
    assert got == want, f"differing_positions({a:#b}, {b:#b}) returned {got!r}, expected {want!r}"


def test_examples():
    check(0b1011, 0b0110)
    check(0, 255)
    check(1, 4)


def test_equal_numbers_differ_nowhere():
    check(5, 5)
    check(0, 0)
    check(123456, 123456)


def test_the_order_does_not_matter():
    check(0b110010, 0b000111)
    check(0b000111, 0b110010)


def test_one_number_is_zero():
    # against 0, the answer is the number of switches that are on in the other number
    check(0, 0b10110)
    check(0b1000000, 0)


def test_numbers_of_different_lengths():
    check(1, 0b100000000)
    check(0b111, 0b111000)


def test_all_64_switches_of_a_machine_word():
    check(1 << 63, 0)
    check((1 << 64) - 1, 0)
    check((1 << 63) | 5, (1 << 62) | 4)
    check((1 << 64) - 1, 1 << 40)


@pytest.mark.not_for("cpp", "rust", reason="the numbers have 64 bits there")
def test_wider_than_64_switches():
    check(1 << 100, 0)
    check((1 << 100) - 1, 0)
    check((1 << 70) | 5, (1 << 69) | 4)


def test_random_against_comparing_the_digits():
    rng = random.Random(15)
    for _ in range(400):
        check(rng.randrange(0, 1 << rng.randint(1, 20)), rng.randrange(0, 1 << rng.randint(1, 20)))
