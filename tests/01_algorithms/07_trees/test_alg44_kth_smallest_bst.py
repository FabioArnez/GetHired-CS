import random

from gymlib.loader import load_for

m = load_for(__file__)


def bst_from(values):
    """Insert values (distinct) into a plain, unbalanced BST, iteratively."""
    root = None
    for v in values:
        if root is None:
            root = m.TreeNode(v)
            continue
        node = root
        while True:
            side = "left" if v < node.val else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, m.TreeNode(v))
                break
            node = child
    return root


def check(values, k, want):
    got = m.kth_smallest(m.from_level_list(values), k)
    assert got == want, f"kth_smallest(from_level_list({values}), {k}) = {got}, expected {want}"


def test_examples():
    check([3, 1, 4, None, 2], 1, 1)
    check([5, 3, 6, 2, 4, None, None, 1], 3, 3)


def test_every_k_on_the_examples():
    for k, want in enumerate([1, 2, 3, 4], start=1):
        check([3, 1, 4, None, 2], k, want)
    for k, want in enumerate([1, 2, 3, 4, 5, 6], start=1):
        check([5, 3, 6, 2, 4, None, None, 1], k, want)


def test_single_node():
    check([-7], 1, -7)


def test_random_bsts_every_k():
    rng = random.Random(1)
    for _ in range(100):
        values = rng.sample(range(-100, 100), rng.randint(1, 30))
        root = bst_from(values)
        ordered = sorted(values)
        for k in range(1, len(values) + 1):
            got = m.kth_smallest(root, k)
            assert got == ordered[k - 1], (
                f"kth_smallest(bst of {values}, {k}) = {got}, expected {ordered[k - 1]}"
            )


def chain(values, side):
    root = node = m.TreeNode(values[0])
    for v in values[1:]:
        setattr(node, side, m.TreeNode(v))
        node = getattr(node, side)
    return root


def test_deep_chains_need_an_explicit_stack():
    # 5000 nodes in a line: a recursive in-order traversal hits Python's recursion limit.
    n = 5000
    left_chain = chain(list(range(n, 0, -1)), "left")  # n at the root, 1 at the bottom
    right_chain = chain(list(range(1, n + 1)), "right")  # 1 at the root, n at the bottom
    for k in (1, n // 2, n):
        got = m.kth_smallest(left_chain, k)
        assert got == k, f"kth_smallest on a left-leaning chain 1..{n} with k={k}: got {got}, expected {k}"
        got = m.kth_smallest(right_chain, k)
        assert got == k, f"kth_smallest on a right-leaning chain 1..{n} with k={k}: got {got}, expected {k}"
