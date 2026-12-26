import random
from collections import deque

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def brute(coins, amount):
    """Try every count of every coin (exhaustive; tiny inputs only)."""
    best = -1

    def go(i, remaining, used):
        nonlocal best
        if remaining == 0:
            if best == -1 or used < best:
                best = used
            return
        if i == len(coins):
            return
        for k in range(remaining // coins[i] + 1):
            go(i + 1, remaining - k * coins[i], used + k)

    go(0, amount, 0)
    return best


def bfs(coins, amount):
    """Shortest path from 0 to amount where each edge adds one coin (independent reference)."""
    if amount == 0:
        return 0
    dist = {0: 0}
    queue = deque([0])
    while queue:
        a = queue.popleft()
        for c in coins:
            b = a + c
            if b == amount:
                return dist[a] + 1
            if b < amount and b not in dist:
                dist[b] = dist[a] + 1
                queue.append(b)
    return -1


def check(coins, amount, want):
    original = list(coins)
    try:
        got = m.coin_change(coins, amount)
    except RecursionError:
        pytest.fail(
            f"RecursionError for amount={amount}: top-down recursion is too deep for Python. "
            "Fill a table best[0..amount] bottom-up instead (see the DP guide)."
        )
    assert got == want, f"coin_change({original}, {amount}) = {got}, expected {want}"
    assert coins == original, "coin_change must not modify `coins`"


def test_examples():
    check([2, 5, 10], 17, 3)
    check([1, 3, 4], 6, 2)
    check([4], 6, -1)
    check([7], 0, 0)


def test_greedy_is_wrong():
    # Largest-first would take 25 + 1*5 = 6 coins; 10 + 10 + 10 = 3 coins.
    check([1, 10, 25], 30, 3)
    check([9, 6, 1], 12, 2)


def test_unreachable():
    check([4, 6], 7, -1)
    check([5, 10], 3, -1)
    check([3], 1, -1)


def test_coin_bigger_than_amount():
    check([2**31 - 1], 5, -1)
    check([2**31 - 1, 1], 3, 3)


def test_random_against_exhaustive_search():
    rng = random.Random(9)
    for _ in range(200):
        coins = rng.sample(range(1, 16), rng.randint(1, 4))
        amount = rng.randint(0, 30)
        check(coins, amount, brute(coins, amount))


def test_random_against_bfs():
    rng = random.Random(10)
    for _ in range(40):
        coins = rng.sample(range(2, 60), rng.randint(1, 6))
        amount = rng.randint(0, 500)
        check(coins, amount, bfs(coins, amount))


def test_large_amount_bottom_up():
    check([1, 5, 10, 25], 10_000, 400)
    check([7, 13, 29, 101], 9_999, bfs([7, 13, 29, 101], 9_999))
