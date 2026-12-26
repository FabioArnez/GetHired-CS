import bisect
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(weights):
    """The statement, word for word: sort the rocks again before every round."""
    rocks = list(weights)
    while len(rocks) > 1:
        rocks.sort()
        first = rocks.pop()
        second = rocks.pop()
        if first != second:
            rocks.append(first - second)
    return rocks[0] if rocks else 0


def with_sorted_list(weights):
    """A second reference that is fast enough for the large test: a sorted list and bisect.insort."""
    rocks = sorted(weights)
    while len(rocks) > 1:
        first = rocks.pop()
        second = rocks.pop()
        if first != second:
            bisect.insort(rocks, first - second)
    return rocks[0] if rocks else 0


def check(weights):
    got = m.last_rock(list(weights))
    want = brute(weights)
    assert got == want, f"last_rock({weights}) returned {got!r}, expected {want!r}"


def test_examples():
    check([2, 7, 4, 1, 8, 1])
    check([5, 5])
    check([10, 4])


def test_fewer_than_two_rocks():
    check([9])
    check([])
    check([3, 1])  # together with an input that reaches the missing lines


def test_equal_rocks_destroy_each_other():
    check([4, 4, 4, 4])
    check([6, 6, 6])


def test_the_rest_goes_back_and_may_be_the_heaviest():
    # 100 and 1 leave 99, which is still heavier than everything else
    check([100, 1, 2, 3])
    check([50, 20, 20])


def test_the_two_heaviest_are_taken_not_the_two_lightest():
    check([1, 2, 10])
    check([3, 8, 5])


def test_random_against_sorting_every_round():
    rng = random.Random(5)
    for _ in range(300):
        weights = [rng.randint(1, 30) for _ in range(rng.randint(2, 10))]
        check(weights)
        assert with_sorted_list(weights) == brute(weights)


def test_large_input_in_n_log_n():
    rng = random.Random(6)
    n = 40_000
    weights = [rng.randint(1, 10**9) for _ in range(n)]
    start = time.perf_counter()
    got = m.last_rock(list(weights))
    elapsed = time.perf_counter() - start
    want = with_sorted_list(weights)
    assert got == want, f"last_rock on {n} random rocks returned {got!r}, expected {want!r}"
    assert elapsed < 1.0, (
        f"last_rock took {elapsed:.2f} s for {n} rocks, expected well under a second: "
        "take the heaviest rocks with heapq.heappop, not with a search or a sort inside the loop"
    )
