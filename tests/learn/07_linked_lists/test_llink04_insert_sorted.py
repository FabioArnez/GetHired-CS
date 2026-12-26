import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def check(values, x):
    head = m.from_list(list(values))
    original = nodes_of(head)
    result = m.insert_sorted(head, x)
    call = f"insert_sorted(from_list({values}), {x})"
    assert isinstance(result, m.ListNode), f"{call} returned {result!r}, expected the first node of the result"
    got = m.to_list(result)  # raises ValueError with a clear message if the links form a cycle
    want = sorted(list(values) + [x])
    assert got == want, f"{call} gives {got}, expected {want}"
    old = {id(node) for node in original}
    after = nodes_of(result)
    kept = [node for node in after if id(node) in old]
    assert [id(node) for node in kept] == [id(node) for node in original], (
        f"{call}: the nodes that were in the list must stay the same objects in the same order "
        "(change links; do not rebuild the list)"
    )
    fresh = [node for node in after if id(node) not in old]
    assert len(fresh) == 1 and fresh[0].val == x, (
        f"{call}: expected exactly one new node, holding {x}; found {len(fresh)} new node(s)"
    )


def test_examples():
    check([2, 5, 8], 6)
    check([2, 5, 8], 1)
    check([2, 5, 8], 9)
    check([4, 4], 4)
    check([], 3)


def test_in_front_of_the_first_node():
    check([10, 20, 30], 5)
    check([10], 9)
    check([10, 10], 10)


def test_behind_the_last_node():
    check([10, 20, 30], 35)
    check([10], 11)


def test_empty_list():
    check([], 0)
    check([], -4)


def test_equal_values():
    check([1, 3, 3, 3, 7], 3)
    check([3, 3], 2)
    check([3, 3], 5)


def test_negative_values():
    check([-9, -4, 0, 6], -5)
    check([-9, -4, 0, 6], -10)


def test_every_place_in_a_small_list():
    values = [10, 20, 30, 40, 50]
    for x in range(5, 60, 5):
        check(values, x)


def test_random_against_sorted():
    rng = random.Random(14)
    for _ in range(300):
        values = sorted(rng.randint(-8, 8) for _ in range(rng.randint(0, 10)))
        check(values, rng.randint(-10, 10))


def test_long_list():
    n = 100_000
    values = list(range(0, 2 * n, 2))
    for x in (-1, n + 1, 2 * n + 5):
        got = m.to_list(m.insert_sorted(m.from_list(values), x))
        want = sorted(values + [x])
        assert got == want, f"insert_sorted into a list of {n} nodes with x = {x} gives a wrong list"
