import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(items, queries):
    return [items.index(q) if q in items else -1 for q in queries]  # searches the list for every query


def check(items, queries):
    got = m.first_positions(list(items), list(queries))
    want = brute(items, queries)
    assert got == want, f"first_positions({items}, {queries}) returned {got!r}, expected {want!r}"


def test_examples():
    check(["b", "a", "b", "c"], ["b", "c", "z"])
    check(["x", "x"], ["x", "x"])
    check([], ["q"])
    check(["q"], [])


def test_first_position_not_the_last():
    check(["a", "b", "a", "b", "a"], ["a", "b"])
    check(["k", "k", "k"], ["k"])


def test_unknown_queries_give_minus_one():
    check(["a", "b"], ["c", "d", "a"])
    check([], ["a", "a"])


def test_unknown_queries_do_not_become_known():
    # "z" is asked twice, and "a" is asked after it: all three answers must come from `items` alone
    check(["a"], ["z", "z", "a"])


def test_answers_follow_the_order_of_the_queries():
    check(["p", "q", "r", "s"], ["s", "p", "r", "q", "p"])


def test_empty_inputs():
    check([], [])
    check([], ["a"])
    check(["a"], [])


def test_random_against_list_search():
    rng = random.Random(4)
    letters = "abcdefg"
    for _ in range(300):
        items = [rng.choice(letters) for _ in range(rng.randint(0, 10))]
        queries = [rng.choice(letters) for _ in range(rng.randint(0, 6))]
        check(items, queries)


def test_large_input_one_lookup_per_query():
    n = 100_000
    items = [f"item{i}" for i in range(n)] * 2  # every string appears twice: positions i and n + i
    queries = [f"item{i}" for i in range(n - 1, -1, -1)] + ["missing"] * 1000
    start = time.perf_counter()
    got = m.first_positions(items, queries)
    elapsed = time.perf_counter() - start
    want = list(range(n - 1, -1, -1)) + [-1] * 1000
    assert got == want, (
        f"wrong answer on {2 * n} items and {len(queries)} queries: got {got[:3]} ..., expected {want[:3]} ..."
    )
    assert elapsed < 1.0, (
        f"first_positions took {elapsed:.2f} s on {2 * n} items and {len(queries)} queries, expected a fraction "
        "of a second: is the list searched for every query?"
    )
