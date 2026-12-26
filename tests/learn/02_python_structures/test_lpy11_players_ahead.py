import bisect
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(scores, new):
    return sum(1 for s in scores if s > new)


def check(scores, new):
    got = m.players_ahead(list(scores), new)
    want = brute(scores, new)
    assert got == want, f"players_ahead({scores}, {new}) returned {got!r}, expected {want!r}"


def test_examples():
    board = [90, 80, 80, 60]
    check(board, 85)
    check(board, 80)
    check(board, 95)
    check(board, 10)
    check([], 50)


def test_equal_scores_are_not_ahead():
    check([70, 70, 70], 70)
    check([90, 70, 70, 70, 50], 70)
    check([90, 90, 50], 90)


def test_new_score_above_everybody():
    check([30, 20, 10], 31)
    check([5], 9)


def test_new_score_below_everybody():
    # the answer is len(scores): the range must start with hi = len(scores)
    check([30, 20, 10], 9)
    check([5], 1)
    check([8, 8], 3)


def test_every_position_of_a_small_board():
    board = [50, 40, 40, 30, 20, 20, 20, 10]
    for new in range(5, 56):
        check(board, new)


def test_negative_scores():
    check([3, 0, -2, -2, -7], -2)
    check([3, 0, -2, -2, -7], -5)


def test_random_against_counting():
    rng = random.Random(12)
    for _ in range(400):
        scores = sorted((rng.randint(0, 15) for _ in range(rng.randint(0, 12))), reverse=True)
        check(scores, rng.randint(-1, 16))


def test_large_board_needs_halving():
    rng = random.Random(13)
    n = 1_000_000
    scores = list(range(2 * n, 0, -2))  # 2 000 000, 1 999 998, ..., 2: sorted downwards
    upwards = scores[::-1]
    queries = [rng.randint(-5, 2 * n + 5) for _ in range(3000)]
    start = time.perf_counter()
    for k, new in enumerate(queries):
        got = m.players_ahead(scores, new)
        want = n - bisect.bisect_right(upwards, new)  # all the scores, minus those that are <= new
        assert got == want, f"on a board of {n} scores, players_ahead(scores, {new}) returned {got!r}, expected {want!r}"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, (
            f"too slow: {k + 1} of {len(queries)} searches on a board of {n} scores took {elapsed:.2f} s. "
            "Each search should look at about 20 scores: does every round throw away half of the range?"
        )
