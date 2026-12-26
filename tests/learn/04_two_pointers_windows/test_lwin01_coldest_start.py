import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(temps, k):
    best_start = 0
    for start in range(len(temps) - k + 1):
        if sum(temps[start : start + k]) < sum(temps[best_start : best_start + k]):
            best_start = start
    return best_start


def check(temps, k):
    got = m.coldest_start(list(temps), k)
    want = brute(temps, k)
    assert got == want, f"coldest_start({temps}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([5, 1, 2, 6, 1, 1], 2)
    check([3, 1, 2, 1, 2], 2)
    check([2, -3, 4, -3], 1)
    check([4, 7], 2)


def test_it_returns_the_start_and_not_the_end():
    check([9, 9, 9, 1, 1, 1, 9], 3)  # the coldest stretch is days 3 to 5: the answer is 3
    check([8, 8, 0, 0], 2)  # the coldest stretch is the last one


def test_ties_go_to_the_earliest_stretch():
    check([2, 2, 2, 2, 2], 2)
    check([4, 1, 5, 1, 4, 1], 1)
    check([6, 1, 3, 1, 3, 7], 2)


def test_coldest_stretch_at_the_very_start():
    check([0, 1, 5, 6, 7], 2)
    check([1, 1, 1, 9, 9, 9, 9], 3)


def test_negative_temperatures():
    check([-2, 3, -6, 1, -4, -1], 2)
    check([-1, -1, -5, -1], 3)


def test_k_equal_to_one_and_k_equal_to_the_length():
    check([5, 3, 8, 3, 9], 1)
    check([5, 3, 8], 3)  # one window only: the loop never runs
    check([3, 8, 5, 1], 3)


def test_random_against_adding_every_stretch_up():
    rng = random.Random(11)
    for _ in range(400):
        n = rng.randint(2, 12)
        temps = [rng.randint(-5, 5) for _ in range(n)]
        check(temps, rng.randint(1, n - 1))


def test_large_input_needs_the_update():
    n, k = 400_000, 200_000
    temps = [3] * n
    temps[150_000 : 150_000 + k] = [2] * k  # one cold spell of exactly k days
    got = m.coldest_start(temps, k)
    assert got == 150_000, (
        f"{n} days at 3 degrees with a spell of {k} days at 2 degrees that starts on day 150000: "
        f"expected 150000, got {got!r}"
    )
