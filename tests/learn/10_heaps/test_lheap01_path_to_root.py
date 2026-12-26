import heapq
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(h, i):
    """Find each parent by searching for the index whose child is i: slow, and no parent formula."""
    path = [h[i]]
    while i != 0:
        i = next(p for p in range(i) if i in (2 * p + 1, 2 * p + 2))
        path.append(h[i])
    return path


def check(h, i):
    before = list(h)
    got = m.path_to_root(h, i)
    want = brute(before, i)
    assert got == want, f"path_to_root({before}, {i}) returned {got!r}, expected {want!r}"
    assert h == before, f"path_to_root({before}, {i}) changed the list to {h}: it must only read it"


def test_examples():
    h = [2, 5, 3, 9, 6, 8, 4]
    check(h, 4)
    check(h, 6)
    check(h, 1)


def test_the_root_is_its_own_path():
    check([2, 5, 3, 9, 6, 8, 4], 0)
    check([7], 0)


def test_left_and_right_children_share_a_parent():
    h = [1, 4, 2, 7, 5, 3, 6, 9, 8]
    for i in range(len(h)):
        check(h, i)


def test_every_index_of_random_heaps():
    rng = random.Random(4)
    for _ in range(120):
        h = rng.sample(range(100), rng.randint(1, 16))
        heapq.heapify(h)
        for i in range(len(h)):
            check(h, i)


def test_lists_that_are_not_heaps_work_too():
    # the path is a matter of positions only
    rng = random.Random(5)
    for _ in range(60):
        h = [rng.randint(0, 9) for _ in range(rng.randint(1, 12))]
        check(h, rng.randrange(len(h)))


def test_a_long_list_needs_few_steps():
    n = 1_000_000
    h = list(range(n))
    got = m.path_to_root(h, n - 1)
    assert len(got) == 20, f"the path from the last of {n} items has 20 values, got {len(got)}"
    assert got[0] == n - 1 and got[-1] == 0, f"the path must start at h[{n - 1}] and end at h[0], got {got[:2]} ... {got[-2:]}"
    assert all(a > b for a, b in zip(got, got[1:])), f"in a sorted list the path must fall on the way up, got {got}"
