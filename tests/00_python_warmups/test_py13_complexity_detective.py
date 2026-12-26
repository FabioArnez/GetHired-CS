import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def timed(f, *args):
    start = time.perf_counter()
    out = f(*args)
    return out, time.perf_counter() - start


def test_examples():
    assert m.common_items([3, 1, 3, 2], [3, 2, 9]) == [3, 3, 2]
    assert m.round_robin([3, 1, 2], 1) == [1, 2, 0]
    assert m.dedupe(["b", "a", "b", "c", "a"]) == ["b", "a", "c"]


def test_edge_cases_match_slow_versions():
    cases = [([], []), ([1, 2], []), ([], [1]), ([1, 1, 1], [1])]
    for a, b in cases:
        assert m.common_items(a, b) == m.common_items_slow(a, b), f"common_items({a}, {b})"
    for work, q in [([], 1), ([5], 2), ([2, 2], 2), ([1, 7, 3, 7], 3)]:
        assert m.round_robin(work, q) == m.round_robin_slow(work, q), f"round_robin({work}, {q})"
    for items in ([], [1], [1, 1.0, True], [(1, 2), (1, 2), (2, 1)], ["", "", "x"]):
        assert m.dedupe(items) == m.dedupe_slow(items), f"dedupe({items})"


def test_random_against_slow_versions():
    rng = random.Random(1)
    for _ in range(300):
        a = [rng.randint(0, 9) for _ in range(rng.randint(0, 15))]
        b = [rng.randint(0, 9) for _ in range(rng.randint(0, 15))]
        assert m.common_items(a, b) == m.common_items_slow(a, b), f"common_items({a}, {b})"
        work = [rng.randint(1, 9) for _ in range(rng.randint(0, 10))]
        q = rng.randint(1, 4)
        got, want = m.round_robin(work, q), m.round_robin_slow(work, q)
        assert got == want, f"round_robin({work}, {q}) = {got}, expected {want}"
        items = [rng.choice("abcde") for _ in range(rng.randint(0, 15))]
        assert m.dedupe(items) == m.dedupe_slow(items), f"dedupe({items})"


def test_inputs_are_not_modified():
    a, b, work, items = [1, 2, 2], [2, 3], [2, 1], [3, 3, 1]
    m.common_items(a, b)
    m.round_robin(work, 1)
    m.dedupe(items)
    assert (a, b, work, items) == ([1, 2, 2], [2, 3], [2, 1], [3, 3, 1]), "inputs must not be modified"


def test_common_items_is_fast():
    n = 25_000
    a = list(range(0, 2 * n, 2))  # evens
    b = list(range(1, 2 * n, 2)) + [0, 2 * n - 2]  # odds, plus two evens at the very end
    got, elapsed = timed(m.common_items, a, b)
    assert got == [0, 2 * n - 2], f"got {got[:5]}..."
    assert elapsed < 0.5, f"common_items took {elapsed:.2f} s on n = {n}: is `x in b` still scanning a list?"


def test_round_robin_is_fast():
    n = 100_000
    work = [1 + i % 3 for i in range(n)]
    got, elapsed = timed(m.round_robin, work, 1)
    want = sorted(range(n), key=lambda i: (work[i], i))  # 1-turn tasks first, then 2, then 3
    assert got == want, "wrong completion order on the large input"
    assert elapsed < 0.5, f"round_robin took {elapsed:.2f} s on {n} tasks: is the queue still a list with pop(0)?"


def test_dedupe_is_fast():
    n = 20_000
    items = list(range(n)) + list(range(n))
    got, elapsed = timed(m.dedupe, items)
    assert got == list(range(n)), "wrong result on the large input"
    assert elapsed < 0.5, f"dedupe took {elapsed:.2f} s on {2 * n} items: are you scanning the output list?"
