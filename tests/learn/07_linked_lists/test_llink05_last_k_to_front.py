import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def brute(items, k):
    return items[-k:] + items[:-k]


def check(values, k):
    head = m.from_list(list(values))
    original = nodes_of(head)
    result = m.last_k_to_front(head, k)
    call = f"last_k_to_front(from_list({values}), {k})"
    got = m.to_list(result)  # raises ValueError with a clear message if the links form a cycle
    want = brute(list(values), k)
    assert got == want, f"{call} gives {got}, expected {want}"
    assert [id(node) for node in nodes_of(result)] == [id(node) for node in brute(original, k)], (
        f"{call}: the values are right, but the result must be made of the original nodes "
        "(change links; do not change values or build new nodes)"
    )


def test_examples():
    check([1, 2, 3, 4, 5], 2)
    check([1, 2, 3, 4, 5], 4)
    check([7, 8], 1)


def test_k_is_one():
    check([10, 20, 30], 1)
    check([10, 20, 30, 40, 50, 60], 1)


def test_all_but_the_first_node():
    check([10, 20, 30], 2)
    check([10, 20, 30, 40, 50, 60], 5)


def test_repeated_values():
    check([4, 4, 4, 4], 2)
    check([1, 2, 1, 2, 1], 3)


def test_every_k_for_small_lists():
    for n in range(2, 9):
        values = list(range(100, 100 + n))
        for k in range(1, n):
            check(values, k)


def test_random_lists():
    rng = random.Random(15)
    for _ in range(200):
        n = rng.randint(2, 20)
        check([rng.randint(-5, 5) for _ in range(n)], rng.randint(1, n - 1))


def test_long_list_in_one_walk():
    n = 100_000
    values = list(range(n))
    for k in (1, n // 3, n - 1):
        got = m.to_list(m.last_k_to_front(m.from_list(values), k))
        assert got == brute(values, k), f"last_k_to_front on a list of {n} nodes with k = {k} gives a wrong list"
