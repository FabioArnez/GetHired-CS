import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def expected_order(n):
    """Indices 0, n-1, 1, n-2, 2, ... - one from the front, one from the back."""
    order, i, j = [], 0, n - 1
    while i <= j:
        order.append(i)
        if i != j:
            order.append(j)
        i, j = i + 1, j - 1
    return order


def walk(head, limit):
    """Up to `limit` + 1 nodes from head, so a cycle cannot make the test loop forever."""
    out = []
    while head is not None and len(out) <= limit:
        out.append(head)
        head = head.next
    return out


def check(values):
    head = m.from_list(list(values))
    original = nodes_of(head)
    original_vals = [node.val for node in original]
    m.reorder(head)
    n = len(values)
    got_nodes = walk(head, n)
    want_nodes = [original[k] for k in expected_order(n)]
    got_vals = [node.val for node in got_nodes]
    want_vals = [values[k] for k in expected_order(n)]
    assert len(got_nodes) <= n, (
        f"reorder(from_list({values})): following next from the head visits more than {n} nodes - "
        "the list now has a cycle (did you cut it at the middle?)"
    )
    assert got_vals == want_vals, f"reorder(from_list({values})) gives {got_vals}, expected {want_vals}"
    assert [node.val for node in original] == original_vals, (
        f"reorder(from_list({values})) changed node values: relink the nodes, do not edit .val"
    )
    assert [id(x) for x in got_nodes] == [id(x) for x in want_nodes], (
        f"reorder(from_list({values})): the values are right but the NODES are not in the required order; "
        "relink the original nodes instead of creating new ones or copying values"
    )
    if got_nodes:
        assert got_nodes[-1].next is None, f"reorder(from_list({values})): the last node's next must be None"


def test_examples():
    for values, want in (([1, 2, 3, 4], [1, 4, 2, 3]), ([1, 2, 3, 4, 5], [1, 5, 2, 4, 3]), ([1, 2], [1, 2])):
        head = m.from_list(values)
        m.reorder(head)
        got = m.to_list(head)
        assert got == want, f"reorder(from_list({values})) gives {got}, expected {want}"
    m.reorder(None)  # must not raise


def test_tiny_lists():
    check([])
    check([7])
    check([1, 2])
    check([1, 2, 3])


def test_every_length_up_to_12():
    for n in range(13):  # even and odd lengths: the middle is where the off-by-one bugs live
        check(list(range(100, 100 + n)))


def test_no_cycle_is_left_behind():
    for n in (2, 3, 4, 5, 8, 9):
        head = m.from_list(list(range(n)))
        m.reorder(head)
        got = walk(head, n)
        assert len(got) == n and got[-1].next is None, (
            f"after reorder on {n} nodes the list must end with next = None after exactly {n} nodes "
            f"(walked {len(got)} nodes{' or more' if len(got) > n else ''})"
        )


def test_duplicate_values():
    # Equal values make a values-only check meaningless: check() compares node identity.
    check([5, 5, 5, 5])
    check([1, 1, 2, 2, 1])
    check([0, 3, 0, 3, 0, 3])


def test_random_lists():
    rng = random.Random(1)
    for _ in range(200):
        check([rng.randint(0, 3) for _ in range(rng.randint(0, 40))])


def test_long_list_needs_iteration():
    n = 100_000  # a recursive solution raises RecursionError long before this
    head = m.from_list(list(range(n)))
    original = nodes_of(head)
    start = time.perf_counter()
    m.reorder(head)
    elapsed = time.perf_counter() - start
    got = walk(head, n)
    order = expected_order(n)
    assert len(got) == n, (
        f"after reorder on {n} nodes, walking from the head visits {len(got)} nodes (a cycle, or lost nodes)"
    )
    bad = next((k for k in range(n) if got[k] is not original[order[k]]), None)
    assert bad is None, (
        f"reorder on {n} nodes: position {bad} holds the node with value {got[bad].val}, expected {order[bad]}"
    )
    assert got[-1].next is None, "the last node's next must be None"
    assert elapsed < 1.0, f"too slow: reorder took {elapsed:.2f} s on {n} nodes; the O(n) solution takes ~20 ms"
