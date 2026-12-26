import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.randint(-50, 50))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(-50, 50))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def ref_view(root):
    """Reference: collect every level with a DFS, keep the last value of each."""
    levels = []
    stack = [(root, 0)] if root else []
    while stack:
        node, d = stack.pop()
        if d == len(levels):
            levels.append([])
        levels[d].append(node.val)
        for child in (node.right, node.left):
            if child is not None:
                stack.append((child, d + 1))
    return [level[-1] for level in levels]


def check(values, want):
    got = m.right_side_view(m.from_level_list(values))
    assert got == want, f"right_side_view(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([1, 2, 3, None, 5, None, 4], [1, 3, 4])
    check([1, 2, 3, 4], [1, 3, 4])
    check([], [])


def test_small_trees():
    check([1], [1])
    check([1, None, 3], [1, 3])
    check([1, 2], [1, 2])


def test_left_subtree_is_deeper():
    # The right spine is 1 -> 3; below that only left-side nodes remain visible.
    check([1, 2, 3, 4, 5, None, None, 6, None, None, 7], [1, 3, 5, 7])


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(0, 50))
        values = m.to_level_list(root)
        got, want = m.right_side_view(root), ref_view(root)
        assert got == want, f"right_side_view(from_level_list({values})) = {got}, expected {want}"


def test_wide_tree():
    # In C++ and Rust, taking nodes from the front of a vector only shows on a wide level, and after several calls.
    depth, calls = (13, 80) if langs.compiled() else (12, 1)
    n = 2**depth - 1  # a complete tree: the last node of every level is on the right spine
    root = m.from_level_list(list(range(n)))
    want = [2 ** (d + 1) - 2 for d in range(depth)]
    for _ in range(calls):
        got = m.right_side_view(root)
        assert got == want, f"right_side_view of a complete tree of {n} nodes = {got}, expected {want}"
