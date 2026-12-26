import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def price_in(entries, name):
    """The price of `name` in a list of (name, price) tuples, or None: a plain search."""
    for entry_name, price in entries:
        if entry_name == name:
            return price
    return None


def brute(old, new):
    added = sorted(name for name, _ in new if price_in(old, name) is None)
    removed = sorted(name for name, _ in old if price_in(new, name) is None)
    changed = sorted(name for name, price in old if price_in(new, name) not in (None, price))
    return added, removed, changed


def run(old, new):
    got = m.price_changes(list(old), list(new))
    assert isinstance(got, (tuple, list)) and len(got) == 3, (
        f"price_changes({old}, {new}) returned {got!r}, expected a tuple of three lists (added, removed, changed)"
    )
    return [list(part) for part in got]


def check(old, new):
    got = run(old, new)
    want = brute(old, new)
    for label, got_part, want_part in zip(("added", "removed", "changed"), got, want):
        assert got_part == want_part, (
            f"price_changes({old}, {new}): {label} is {got_part!r}, expected {want_part!r} (sorted alphabetically)"
        )


def test_examples():
    check([("tea", 3), ("milk", 2), ("jam", 5)], [("jam", 6), ("tea", 3), ("rice", 4)])
    check([], [("a", 1)])
    check([("a", 1)], [("a", 1)])
    check([("b", 1), ("a", 1)], [])


def test_nothing_changed():
    check([("x", 1), ("y", 2)], [("y", 2), ("x", 1)])
    check([], [])
    check([("x", 1)], [("x", 2)])


def test_each_group_is_sorted():
    old = [("pear", 1), ("fig", 2), ("kiwi", 3), ("lime", 4), ("plum", 5), ("date", 6)]
    new = [("plum", 9), ("nut", 1), ("fig", 8), ("yam", 2), ("kiwi", 7), ("bean", 3)]
    check(old, new)


def test_same_price_under_another_name_is_not_a_change():
    check([("a", 5), ("b", 7)], [("a", 7), ("b", 5)])
    check([("a", 5)], [("b", 5)])


def test_price_zero_is_a_price():
    check([("a", 0)], [("a", 1)])
    check([("a", 1)], [("a", 0)])
    check([("a", 0)], [("a", 0), ("b", 0)])


def test_inputs_are_not_modified():
    old, new = [("b", 1), ("a", 2)], [("c", 3), ("a", 4)]
    got = run(old, new)
    assert got == [["c"], ["b"], ["a"]], f"price_changes({old}, {new}) returned {got!r}, expected (['c'], ['b'], ['a'])"
    assert old == [("b", 1), ("a", 2)] and new == [("c", 3), ("a", 4)], "price_changes must not change its inputs"


def test_random_against_list_search():
    rng = random.Random(13)
    names = "abcdefgh"
    for _ in range(300):
        old = [(n, rng.randint(0, 3)) for n in rng.sample(names, rng.randint(0, 6))]
        new = [(n, rng.randint(0, 3)) for n in rng.sample(names, rng.randint(0, 6))]
        check(old, new)


def test_large_lists_without_searching():
    n = 60_000
    old = [(f"n{i}", i) for i in range(n)]  # names n0 ... n59999
    new = [(f"n{i}", i + (i % 1000 == 0)) for i in range(n // 2, n + n // 2)]  # n30000 ... n89999
    new.reverse()
    start = time.perf_counter()
    got = run(old, new)
    elapsed = time.perf_counter() - start
    want = [
        sorted(f"n{i}" for i in range(n, n + n // 2)),
        sorted(f"n{i}" for i in range(n // 2)),
        sorted(f"n{i}" for i in range(n // 2, n) if i % 1000 == 0),
    ]
    for label, got_part, want_part in zip(("added", "removed", "changed"), got, want):
        assert got_part == want_part, (
            f"on two lists of {n} entries: {label} has {len(got_part)} names starting {got_part[:3]}, "
            f"expected {len(want_part)} names starting {want_part[:3]}"
        )
    assert elapsed < 1.0, (
        f"price_changes took {elapsed:.2f} s on two lists of {n} entries, expected a fraction of a second: "
        "is one list searched for every name of the other?"
    )
