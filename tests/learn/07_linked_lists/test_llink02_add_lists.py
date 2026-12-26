import random
from itertools import zip_longest

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def brute(xs, ys):
    return [x + y for x, y in zip_longest(xs, ys, fillvalue=0)]


def check(xs, ys):
    a, b = m.from_list(list(xs)), m.from_list(list(ys))
    given = nodes_of(a) + nodes_of(b)
    result = m.add_lists(a, b)
    call = f"add_lists(from_list({xs}), from_list({ys}))"
    want = brute(xs, ys)
    if not want:
        assert result is None, f"{call} returned {result!r}, expected None for two empty lists"
        return
    assert isinstance(result, m.ListNode), f"{call} returned {result!r}, expected the head of a linked list"
    got = m.to_list(result)
    assert got == want, f"{call} gives {got}, expected {want}"
    assert m.to_list(a) == list(xs) and m.to_list(b) == list(ys), (
        f"{call} changed its arguments: they are now {m.to_list(a)} and {m.to_list(b)}"
    )
    old = {id(node) for node in given}
    assert not any(id(node) in old for node in nodes_of(result)), (
        f"{call}: the result uses a node of `a` or `b`; every node of the result must be a new one"
    )


def test_examples():
    check([1, 2, 3], [10, 20, 30])
    check([1, 2, 3, 4], [10])
    check([], [5, 6])
    check([], [])


def test_first_list_is_shorter():
    check([7], [1, 1, 1])
    check([2, 2], [5, 5, 5, 5, 5])


def test_second_list_is_shorter():
    check([1, 1, 1], [7])
    check([4, 5, 6], [])


def test_single_nodes():
    check([3], [4])
    check([3], [])
    check([], [4])


def test_negative_values_and_zero_sums():
    check([5, -5, 0], [-5, 5, 0])
    check([-1, -2], [-3])


def test_random_against_python_lists():
    rng = random.Random(12)
    for _ in range(300):
        xs = [rng.randint(-9, 9) for _ in range(rng.randint(0, 7))]
        ys = [rng.randint(-9, 9) for _ in range(rng.randint(0, 7))]
        check(xs, ys)


def test_long_lists_need_a_tail():
    # walking to the end of the result for every new node would take about n * n / 2 steps here
    n = 60_000
    xs = list(range(n))
    ys = list(range(0, 2 * n, 2)) + [1, 1, 1]
    got = m.to_list(m.add_lists(m.from_list(xs), m.from_list(ys)))
    want = brute(xs, ys)
    assert got == want, f"add_lists on lists of {n} and {n + 3} nodes: the result is wrong (first values {got[:5]}, expected {want[:5]})"
