import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(k, total):
    """Roll every sequence of k dice and keep the ones with the right total."""
    return [list(faces) for faces in itertools.product(range(1, 7), repeat=k) if sum(faces) == total]


def check(k, total):
    got = m.dice_rolls(k, total)
    want = brute(k, total)
    assert isinstance(got, list) and all(isinstance(roll, list) for roll in got), (
        f"dice_rolls({k}, {total}) must return a list of lists, got {got!r}"
    )
    assert sorted(got) == sorted(want), f"dice_rolls({k}, {total}) returned {got!r}, expected (in any order) {want!r}"


def test_examples():
    check(2, 4)
    check(3, 4)
    check(2, 12)
    check(2, 13)
    check(0, 0)
    check(0, 5)


def test_one_die():
    for total in range(0, 9):
        check(1, total)


def test_the_order_of_the_rolls_counts():
    got = m.dice_rolls(2, 4)
    assert [1, 3] in got and [3, 1] in got, f"dice_rolls(2, 4) must contain both [1, 3] and [3, 1], got {got!r}"


def test_totals_out_of_reach():
    check(3, 2)  # three dice show at least 3
    check(3, 19)  # and at most 18
    check(2, 0)
    check(0, 1)


def test_smallest_and_largest_total():
    check(3, 3)
    check(3, 18)
    check(4, 5)
    check(4, 23)


def test_random_against_rolling_everything():
    rng = random.Random(43)
    for _ in range(120):
        k = rng.randint(0, 4)
        check(k, rng.randint(0, 6 * k + 2))


def test_twelve_dice_low_totals_need_the_check_for_too_large():
    got = m.dice_rolls(12, 12)
    assert got == [[1] * 12], f"dice_rolls(12, 12) returned {got!r}, expected one sequence of twelve 1s"
    got = m.dice_rolls(12, 13)
    want = [[1] * i + [2] + [1] * (11 - i) for i in range(12)]
    assert sorted(got) == sorted(want), f"dice_rolls(12, 13) returned {len(got)} sequences, expected the 12 with one 2 and eleven 1s"


def test_twelve_dice_high_totals_need_the_check_for_too_small():
    got = m.dice_rolls(12, 72)
    assert got == [[6] * 12], f"dice_rolls(12, 72) returned {got!r}, expected one sequence of twelve 6s"
    got = m.dice_rolls(12, 71)
    want = [[6] * i + [5] + [6] * (11 - i) for i in range(12)]
    assert sorted(got) == sorted(want), f"dice_rolls(12, 71) returned {len(got)} sequences, expected the 12 with one 5 and eleven 6s"

