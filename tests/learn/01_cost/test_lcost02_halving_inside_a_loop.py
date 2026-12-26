import random

from gymlib.loader import load_for

m = load_for(__file__)


def program(n):
    """The program from the problem statement, run for real."""
    steps = 0
    for i in range(n):
        size = n
        while size > 1:
            size = size // 2
            steps += 1
    for i in range(n):
        steps += 1
    return steps


def by_bit_length(n):
    """An independent count for large n: the halvings of n, rounded down, are n.bit_length() - 1."""
    return n * (n.bit_length() - 1) + n if n > 0 else 0


def check(n, want):
    got = m.count_steps(n)
    assert got == want, f"count_steps({n}) returned {got!r}, expected {want!r}"


def test_examples():
    check(0, 0)
    check(1, 1)
    check(8, 32)
    check(10, 40)


def test_small_n_against_the_real_program():
    for n in range(300):
        check(n, program(n))


def test_random_n_against_the_real_program():
    rng = random.Random(2)
    for _ in range(60):
        n = rng.randint(300, 4000)
        check(n, program(n))


def test_around_powers_of_two():
    # the number of halvings changes exactly at a power of two
    for k in range(1, 40):
        for n in (2**k - 1, 2**k, 2**k + 1):
            check(n, by_bit_length(n))


def test_huge_n_cannot_be_simulated():
    rng = random.Random(3)
    for n in [10**12, 10**12 - 1, 999_999_999_989] + [rng.randint(10**9, 10**12) for _ in range(50)]:
        check(n, by_bit_length(n))
    got = m.count_steps(10**12)
    assert got == 40 * 10**12, f"count_steps(10**12) returned {got!r}, expected {40 * 10**12} (39 halvings, plus 1)"
