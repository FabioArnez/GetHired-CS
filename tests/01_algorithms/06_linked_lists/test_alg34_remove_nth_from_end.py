import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def check(values, n):
    head = m.from_list(list(values))
    original = nodes_of(head)
    new_head = m.remove_nth_from_end(head, n)
    got = m.to_list(new_head)
    k = len(values) - n  # index of the removed node
    want = values[:k] + values[k + 1 :]
    assert got == want, f"remove_nth_from_end(from_list({values}), {n}) gives {got}, expected {want}"
    want_nodes = original[:k] + original[k + 1 :]
    assert [id(x) for x in nodes_of(new_head)] == [id(x) for x in want_nodes], (
        f"remove_nth_from_end(from_list({values}), {n}): the remaining nodes must be the original objects "
        "(unlink the node; do not rebuild the list)"
    )


def test_examples():
    assert m.to_list(m.remove_nth_from_end(m.from_list([1, 2, 3, 4, 5]), 2)) == [1, 2, 3, 5]
    assert m.to_list(m.remove_nth_from_end(m.from_list([1, 2]), 1)) == [1]
    assert m.to_list(m.remove_nth_from_end(m.from_list([1, 2]), 2)) == [2]
    assert m.remove_nth_from_end(m.from_list([1]), 1) is None


def test_remove_head_and_tail():
    check([10, 20, 30], 3)  # the head
    check([10, 20, 30], 1)  # the tail
    check([10, 20, 30], 2)  # the middle


def test_every_n_for_small_lists():
    for length in range(1, 9):
        values = list(range(100, 100 + length))
        for n in range(1, length + 1):
            check(values, n)


def test_repeated_values():
    check([4, 4, 4, 4], 2)
    check([1, 2, 1, 2], 4)


def test_random_lists():
    rng = random.Random(1)
    for _ in range(200):
        length = rng.randint(1, 30)
        values = [rng.randint(-5, 5) for _ in range(length)]
        check(values, rng.randint(1, length))


def test_long_list():
    size = 100_000
    values = list(range(size))
    got = m.to_list(m.remove_nth_from_end(m.from_list(values), size))
    assert got == values[1:], "removing the head of a 100,000-node list failed"
    got = m.to_list(m.remove_nth_from_end(m.from_list(values), 1))
    assert got == values[:-1], "removing the tail of a 100,000-node list failed"
