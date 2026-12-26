import random

from gymlib.loader import load_for

m = load_for(__file__)


def reference(items):
    return len({id(x) for x in items})


def check(pool, pattern):
    """items[k] is the object pool[pattern[k]]: equal numbers in the pattern mean the same object."""
    items = [pool[p] for p in pattern]
    contents = [list(x) for x in pool]
    names = ", ".join(f"p{p}" for p in pattern)
    objects = ", ".join(f"p{k} = {contents[k]}" for k in sorted(set(pattern)))
    call = f"count_objects([{names}])" + (f" with separate objects {objects}" if pattern else "")
    got = m.count_objects(items)
    want = reference(items)
    assert got == want, f"{call} returned {got!r}, expected {want} (count objects, not values)"
    assert all(items[k] is pool[p] for k, p in enumerate(pattern)), f"{call}: the function replaced items of the list"
    assert [list(x) for x in pool] == contents, f"{call}: the function changed the lists, they are now {pool}"


def test_examples():
    check([[1, 2], [1, 2]], [0, 1])
    check([[1, 2], [1, 2]], [0, 0, 0])
    check([[1, 2], [1, 2]], [0, 1, 0, 1])


def test_equal_lists_are_still_separate_objects():
    check([[7], [7], [7]], [0, 1, 2])
    check([[], []], [0, 1])
    check([[3, 3], [3, 3]], [1, 0])


def test_one_object_many_times():
    grid = [[0] * 2] * 3  # the same inner list three times
    got = m.count_objects(grid)
    assert got == 1, f"count_objects([[0] * 2] * 3) returned {got!r}, expected 1 (one inner list, three times)"
    rows = [[0] * 2 for _ in range(3)]  # three separate inner lists
    got = m.count_objects(rows)
    assert got == 3, f"count_objects([[0] * 2 for _ in range(3)]) returned {got!r}, expected 3 (three inner lists)"


def test_same_object_at_distant_positions():
    check([[1], [2], [3]], [0, 1, 2, 0])
    check([[5], [5]], [0, 1, 1, 0, 1])


def test_empty_and_single():
    check([], [])
    check([[4, 4]], [0])


def test_random_against_object_ids():
    rng = random.Random(5)
    for _ in range(300):
        pool = [[rng.randint(0, 1) for _ in range(rng.randint(0, 2))] for _ in range(rng.randint(1, 5))]
        pattern = [rng.randrange(len(pool)) for _ in range(rng.randint(0, 9))]
        check(pool, pattern)
