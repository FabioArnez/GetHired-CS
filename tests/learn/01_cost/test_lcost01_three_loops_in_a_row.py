import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def program(n):
    """The program from the problem statement, run for real."""
    steps = 0
    for i in range(n):  # part A
        steps += 1
    for i in range(n):  # part B
        for k in range(3):
            steps += 1
    for i in range(n):  # part C
        for j in range(i):
            steps += 1
    return steps


def program_part_by_part(n):
    """The same count with part C added up one outer round at a time: O(n), so it can go a little further."""
    return n + 3 * n + sum(i for i in range(n))


def check(n, want):
    got = m.count_steps(n)
    assert not isinstance(got, float), (
        f"count_steps({n}) returned the float {got!r}, expected the whole number {want!r}: divide with // and not /"
    )
    assert got == want, f"count_steps({n}) returned {got!r}, expected {want!r}"


def test_examples():
    check(0, 0)
    check(1, 4)
    check(4, 22)
    check(10, 85)


def test_small_n_against_the_real_program():
    for n in range(150):
        check(n, program(n))


def test_one_more_item_adds_the_right_number_of_steps():
    # the difference between n and n - 1 is 1 (part A) + 3 (part B) + n - 1 (part C)
    for n in (2, 3, 50, 1000):
        got = m.count_steps(n) - m.count_steps(n - 1)
        want = 4 + (n - 1)
        assert got == want, f"count_steps({n}) - count_steps({n - 1}) is {got!r}, expected {want!r} (1 + 3 + {n - 1})"


def test_random_n_against_a_slower_count():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randint(150, 3000)
        check(n, program_part_by_part(n))


def test_huge_n_needs_formulas():
    for n in (10**6, 10**9 + 7, 3 * 10**9):
        want = n + 3 * n + n * (n - 1) // 2
        check(n, want)


@pytest.mark.not_for("cpp", "rust", reason="the answer has more than 64 bits")
def test_largest_n_stays_exact():
    n = 10**12
    check(n, n + 3 * n + n * (n - 1) // 2)
