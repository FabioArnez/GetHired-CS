import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(shifts):
    """For every unit of time, count the shifts that cover it."""
    if not shifts:
        return 0
    lo = min(start for start, _ in shifts)
    hi = max(end for _, end in shifts)
    return sum(1 for t in range(lo, hi) if sum(start <= t < end for start, end in shifts) >= 2)


def check(shifts):
    got = m.time_with_two(copy.deepcopy(shifts))
    want = brute(shifts)
    assert got == want, f"time_with_two({shifts}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[1, 5], [3, 8], [7, 10]])
    check([[1, 10], [2, 6], [4, 8]])
    check([[1, 4], [4, 9]])
    check([[2, 5]])


def test_no_shifts_and_one_shift():
    check([])
    check([[0, 7]])


def test_three_at_once_count_once():
    check([[0, 10], [0, 10], [0, 10]])
    check([[1, 9], [2, 8], [3, 7], [4, 6]])


def test_touching_shifts_share_no_time():
    check([[1, 4], [4, 9]])
    check([[4, 9], [1, 4], [9, 12]])


def test_shifts_that_start_or_end_together():
    check([[2, 6], [2, 9]])
    check([[1, 8], [5, 8]])
    check([[3, 7], [3, 7]])


def test_times_far_from_zero():
    check([[100, 105], [103, 110]])
    check([[50, 60], [70, 80], [75, 90]])


def test_random_against_counting_every_unit():
    rng = random.Random(31)
    for _ in range(400):
        shifts = []
        for _ in range(rng.randint(0, 7)):
            start = rng.randint(0, 18)
            shifts.append([start, start + rng.randint(1, 7)])
        check(shifts)


def test_large_times_need_events():
    # 40,000 shifts with times up to about 10^12: counting unit by unit is out of the question
    n = 40_000
    step = 10**7
    shifts = [[k * step, k * step + step + 9] for k in range(n)]  # each shares 9 units with the next
    random.Random(4).shuffle(shifts)
    want = 9 * (n - 1)
    got = m.time_with_two(shifts)
    assert got == want, f"{n} shifts, each sharing 9 units of time with the next: expected {want}, got {got!r}"
