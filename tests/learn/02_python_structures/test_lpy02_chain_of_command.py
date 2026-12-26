import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(boss, start):
    chain = []
    person = start
    while person != -1:
        chain.insert(0, person)  # the slow way: fine for the small inputs it is used on
        person = boss[person]
    return chain


def check(boss, start):
    given = list(boss)
    got = m.chain_of_command(given, start)
    want = brute(boss, start)
    assert got == want, f"chain_of_command({boss}, {start}) returned {got!r}, expected {want!r}"
    assert given == list(boss), f"chain_of_command({boss}, {start}) changed boss to {given!r}: boss must not change"


def random_company(rng, n):
    """A random boss list: person 0 is the top at first, then the numbers are shuffled."""
    parent = [-1] + [rng.randrange(i) for i in range(1, n)]
    label = list(range(n))
    rng.shuffle(label)
    boss = [0] * n
    for i, p in enumerate(parent):
        boss[label[i]] = -1 if p == -1 else label[p]
    return boss


def test_examples():
    boss = [-1, 0, 0, 1, 3]
    check(boss, 4)
    check(boss, 2)
    check(boss, 0)
    check([2, 0, -1], 1)


def test_person_at_the_top():
    check([-1], 0)
    check([1, -1, 1], 1)


def test_top_is_first_and_start_is_last():
    got = m.chain_of_command([3, 0, 1, -1], 2)
    want = [3, 0, 1, 2]
    assert got == want, f"chain_of_command([3, 0, 1, -1], 2) returned {got!r}, expected {want!r} (top first)"


def test_one_long_line():
    check([-1, 0, 1, 2, 3, 4], 5)
    check([1, 2, 3, 4, 5, -1], 0)


def test_random_against_front_insertion():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 12)
        boss = random_company(rng, n)
        check(boss, rng.randrange(n))


def test_large_chain_is_built_at_the_end():
    n = 500_000
    boss = [i - 1 for i in range(n)]  # 0 is the top, and everyone else reports to the number before theirs
    start = time.perf_counter()
    got = m.chain_of_command(boss, n - 1)
    elapsed = time.perf_counter() - start
    assert got == list(range(n)), f"wrong chain for a line of {n} people: expected [0, 1, 2, ..., {n - 1}]"
    assert elapsed < 1.0, (
        f"chain_of_command took {elapsed:.2f} s on a chain of {n} people, expected well under a second: "
        "is each person inserted at the front of the result?"
    )
