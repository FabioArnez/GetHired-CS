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
    original = nodes_of(head)
    second = m.split_in_half(head)
    call = f"split_in_half(from_list({values}))"
    cut = (len(values) + 1) // 2  # the first half gets the extra node
    want_first, want_second = list(values[:cut]), list(values[cut:])
    got_first = m.to_list(head)
    assert got_first == want_first, (
        f"{call}: the first half (walked from `head`) is {got_first}, expected {want_first}; "
        "the last node of the first half must have next = None"
    )
    if not want_second:
        assert second is None, f"{call} returned {second!r}, expected None (there is no second half)"
        return
    assert isinstance(second, m.ListNode), f"{call} returned {second!r}, expected the first node of the second half"
    got_second = m.to_list(second)
    assert got_second == want_second, f"{call} returned a second half of {got_second}, expected {want_second}"
    assert [id(node) for node in nodes_of(head) + nodes_of(second)] == [id(node) for node in original], (
        f"{call}: the two halves must be made of the original nodes in their order (cut one link; build nothing)"
    )


def test_examples():
    check([1, 2, 3, 4])
    check([1, 2, 3, 4, 5])
    check([7])
    check([])


def test_two_and_three_nodes():
    check([5, 6])
    check([5, 6, 7])


def test_fewer_than_two_nodes():
    check([])
    check([9])


def test_even_lengths():
    check([1, 2, 3, 4, 5, 6])
    check([8, 8, 8, 8, 8, 8, 8, 8])


def test_odd_lengths_give_the_first_half_the_extra_node():
    check([1, 2, 3, 4, 5, 6, 7])
    check([3, 3, 3])


def test_every_length_up_to_sixteen():
    for n in range(17):
        check(list(range(50, 50 + n)))


def test_random_lists():
    rng = random.Random(16)
    for _ in range(200):
        check([rng.randint(-5, 5) for _ in range(rng.randint(0, 25))])


def test_long_lists():
    for n in (100_000, 100_001):
        values = list(range(n))
        head = m.from_list(values)
        second = m.split_in_half(head)
        cut = (n + 1) // 2
        assert m.to_list(head) == values[:cut], f"split_in_half on {n} nodes: the first half must have {cut} nodes"
        assert m.to_list(second) == values[cut:], f"split_in_half on {n} nodes: the second half must have {n - cut} nodes"
