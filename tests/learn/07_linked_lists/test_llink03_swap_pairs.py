import random

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def brute(items):
    out = list(items)
    for i in range(0, len(out) - 1, 2):
        out[i], out[i + 1] = out[i + 1], out[i]
    return out


def check(values):
    head = m.from_list(list(values))
    original = nodes_of(head)
    result = m.swap_pairs(head)
    call = f"swap_pairs(from_list({values}))"
    got = m.to_list(result)  # raises ValueError with a clear message if the links form a cycle
    want = brute(values)
    assert got == want, f"{call} gives {got}, expected {want}"
    assert [node.val for node in original] == list(values), (
        f"{call} changed a `val`; swap the nodes by changing links, not the values"
    )
    assert [id(node) for node in nodes_of(result)] == [id(node) for node in brute(original)], (
        f"{call}: the values are right, but the result must be made of the original nodes in swapped order "
        "(change links; do not swap values or build new nodes)"
    )


def test_examples():
    check([1, 2, 3, 4])
    check([1, 2, 3, 4, 5])


def test_short_lists():
    # no list shorter than two nodes enters the loop; the list of two does
    check([])
    check([7])
    check([7, 8])


def test_odd_length_keeps_the_last_node():
    check([1, 2, 3])
    check([5, 6, 7, 8, 9, 10, 11])


def test_even_length():
    check([4, 3])
    check([9, 8, 7, 6, 5, 4])


def test_equal_values_are_still_swapped_as_nodes():
    check([2, 2, 2, 2])
    check([1, 1, 5])


def test_every_length_up_to_twelve():
    for n in range(2, 13):
        check(list(range(10, 10 + n)))


def test_random_lists():
    rng = random.Random(13)
    for _ in range(200):
        check([rng.randint(-5, 5) for _ in range(rng.randint(2, 14))])


def test_long_list_in_one_walk():
    n = 100_001
    values = list(range(n))
    got = m.to_list(m.swap_pairs(m.from_list(values)))
    want = brute(values)
    assert got == want, f"swap_pairs on a list of {n} nodes is wrong (first values {got[:6]}, expected {want[:6]})"
