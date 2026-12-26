import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(heights, k):
    """Try every sequence of jumps: exponential, for short rows only."""

    def from_stone(i):
        if i == len(heights) - 1:
            return 0
        best = None
        for j in range(1, k + 1):
            if i + j < len(heights):
                cost = abs(heights[i + j] - heights[i]) + from_stone(i + j)
                if best is None or cost < best:
                    best = cost
        return best

    return from_stone(0)


def check(heights, k):
    got = m.cheapest_crossing(list(heights), k)
    want = brute(heights, k)
    assert got == want, f"cheapest_crossing({heights}, {k}) returned {got!r}, expected {want!r}"


EXAMPLES = [
    ([4, 7, 2, 6, 8, 3], 2, 7),
    ([4, 7, 2, 6, 8, 3], 3, 3),
    ([4, 7, 2, 6, 8, 3], 1, 19),
    ([4, 7, 2, 6, 8, 3], 9, 1),
    ([5], 4, 0),
]


def test_examples():
    for heights, k, want in EXAMPLES:
        got = m.cheapest_crossing(list(heights), k)
        assert got == want, f"cheapest_crossing({heights}, {k}) returned {got!r}, expected {want!r}"


def test_one_and_two_stones():
    check([5], 1)
    check([5], 3)
    check([5, 12], 1)
    check([12, 5], 4)


def test_k_of_one_visits_every_stone():
    check([3, 8, 1, 6], 1)
    check([9, 9, 9, 2, 9], 1)


def test_k_larger_than_the_row():
    # the first stones have fewer than k stones behind them: the recurrence must not reach back before stone 0
    check([2, 9, 3, 8, 4, 3], 3)
    check([2, 9, 3, 8, 4, 3], 6)
    check([7, 1, 7, 1, 7], 50)


def test_a_dear_first_jump_can_pay_off():
    # the cheapest next jump is not always part of the cheapest crossing
    check([4, 7, 2, 6, 8], 2)
    check([1, 6, 2, 7, 9, 3, 2], 3)


def test_random_against_trying_every_way():
    rng = random.Random(14)
    for _ in range(300):
        heights = [rng.randint(0, 12) for _ in range(rng.randint(1, 9))]
        check(heights, rng.randint(1, 5))


def test_long_row_is_filled_in_one_pass():
    rng = random.Random(5)
    n, k = 5000, 20
    heights = [rng.randint(0, 1000) for _ in range(n)]
    dp = [0] * n  # the same table, written out here as the reference
    for i in range(1, n):
        dp[i] = min(dp[i - j] + abs(heights[i] - heights[i - j]) for j in range(1, min(k, i) + 1))
    got = m.cheapest_crossing(heights, k)
    assert got == dp[-1], f"on {n} random stones with k = {k}: returned {got!r}, expected {dp[-1]!r}"
