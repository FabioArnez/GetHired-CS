import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def check(xs, ys):
    a, b = m.from_list(list(xs)), m.from_list(list(ys))
    original_ids = {id(n) for n in nodes_of(a) + nodes_of(b)}
    merged = m.merge_two_lists(a, b)
    got = m.to_list(merged)
    want = sorted(xs + ys)
    assert got == want, f"merge_two_lists({xs}, {ys}) gives {got}, expected {want}"
    got_ids = {id(n) for n in nodes_of(merged)}
    assert got_ids == original_ids, (
        f"merge_two_lists({xs}, {ys}): the result must be made of the input nodes, spliced together "
        "(do not create new ListNode objects for the values)"
    )


def test_examples():
    got = m.to_list(m.merge_two_lists(m.from_list([1, 2, 4]), m.from_list([1, 3, 4])))
    assert got == [1, 1, 2, 3, 4, 4]
    assert m.to_list(m.merge_two_lists(None, m.from_list([0]))) == [0]
    assert m.merge_two_lists(None, None) is None


def test_one_side_empty():
    check([], [])
    check([1, 2, 3], [])
    check([], [-5, 0])


def test_single_nodes():
    check([1], [2])
    check([2], [1])
    check([3], [3])


def test_uneven_lengths_and_negatives():
    check([1], [2, 3, 4, 5, 6])
    check([-10, -3, 0, 7, 8, 9], [-4])
    check([5, 5, 5], [5, 5])
    check([1, 2, 3], [4, 5, 6])  # no interleaving at all


def test_random_against_sorted():
    rng = random.Random(1)
    for _ in range(200):
        xs = sorted(rng.randint(-10, 10) for _ in range(rng.randint(0, 15)))
        ys = sorted(rng.randint(-10, 10) for _ in range(rng.randint(0, 15)))
        check(xs, ys)


def test_long_lists_need_iteration():
    n = 50_000  # a recursive merge raises RecursionError long before this
    xs, ys = list(range(0, 2 * n, 2)), list(range(1, 2 * n, 2))
    got = m.to_list(m.merge_two_lists(m.from_list(xs), m.from_list(ys)))
    assert got == list(range(2 * n)), f"merging two lists of {n} nodes gave the wrong result"
