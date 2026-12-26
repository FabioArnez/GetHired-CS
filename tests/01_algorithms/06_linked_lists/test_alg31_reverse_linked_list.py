import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def check(values):
    head = m.from_list(list(values))
    original_nodes = nodes_of(head)
    new_head = m.reverse_list(head)
    got = m.to_list(new_head)
    want = list(reversed(values))
    assert got == want, f"reverse_list(from_list({values})) gives {got}, expected {want}"
    assert [id(n) for n in nodes_of(new_head)] == [id(n) for n in reversed(original_nodes)], (
        "reverse the list in place: the result must consist of the ORIGINAL nodes in reverse order "
        "(do not create new ListNode objects)"
    )


def test_examples():
    assert m.to_list(m.reverse_list(m.from_list([1, 2, 3, 4, 5]))) == [5, 4, 3, 2, 1]
    assert m.to_list(m.reverse_list(m.from_list([1, 2]))) == [2, 1]
    assert m.reverse_list(None) is None


def test_single_node():
    node = m.from_list([42])
    got = m.reverse_list(node)
    assert got is node, "reversing a one-node list must return that same node"
    assert got.next is None


def test_old_head_becomes_tail():
    head = m.from_list([1, 2, 3])
    new_head = m.reverse_list(head)
    assert head.next is None, "after reversing, the old head is the tail: its next must be None (no cycle)"
    assert m.to_list(new_head) == [3, 2, 1]


def test_small_lists_in_place():
    for values in ([], [7], [1, 2], [3, 3, 1], [5, -1, 0, 5, 2]):
        check(values)


def test_random_lists():
    rng = random.Random(1)
    for _ in range(100):
        check([rng.randint(-9, 9) for _ in range(rng.randint(0, 30))])


def test_long_list_needs_iteration():
    n = 100_000  # a recursive solution raises RecursionError long before this
    values = list(range(n))
    got = m.to_list(m.reverse_list(m.from_list(values)))
    assert got == values[::-1], f"reversing a list of {n} nodes gave the wrong order"
