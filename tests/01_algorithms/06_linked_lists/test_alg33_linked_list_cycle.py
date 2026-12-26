import random

from gymlib.loader import load_for

m = load_for(__file__)


def snapshot(head, n):
    """(node, val, next) for the n nodes reachable from head - to check the list is left untouched."""
    out, node = [], head
    for _ in range(n):
        out.append((node, node.val, node.next))
        node = node.next
    return out


def check(values, pos):
    head = m.from_list(list(values), pos)
    before = snapshot(head, len(values))
    got = m.has_cycle(head)
    want = pos >= 0 and len(values) > 0
    assert got == want, f"has_cycle(from_list({values}, pos={pos})) = {got}, expected {want}"
    after = snapshot(head, len(values))
    assert [(id(a), b, id(c)) for a, b, c in after] == [(id(a), b, id(c)) for a, b, c in before], (
        f"has_cycle modified the list from_list({values}, pos={pos}): do not change values or next pointers"
    )


def test_examples():
    assert m.has_cycle(m.from_list([3, 2, 0, -4], pos=1)) is True
    assert m.has_cycle(m.from_list([1, 2], pos=0)) is True
    assert m.has_cycle(m.from_list([1], pos=0)) is True
    assert m.has_cycle(m.from_list([1, 2, 3])) is False
    assert m.has_cycle(None) is False


def test_short_lists_without_cycle():
    for n in range(0, 6):
        check(list(range(n)), -1)  # odd and even lengths: fast must stop safely on None


def test_every_cycle_position():
    for n in range(1, 9):
        for pos in range(n):
            check(list(range(n)), pos)


def test_repeated_values_are_not_a_cycle():
    # Comparing values instead of nodes would wrongly report a cycle here.
    check([1, 1, 1, 1], -1)
    check([7, 7], -1)
    check([5, 5, 5], 2)


def test_random_lists():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randint(0, 40)
        pos = rng.randint(-1, n - 1) if rng.random() < 0.7 else -1
        check([rng.randint(0, 3) for _ in range(n)], pos)


def test_long_lists():
    n = 100_000
    assert m.has_cycle(m.from_list(list(range(n)))) is False
    assert m.has_cycle(m.from_list(list(range(n)), pos=n - 1)) is True  # tail points to itself
    assert m.has_cycle(m.from_list(list(range(n)), pos=0)) is True  # one big loop
