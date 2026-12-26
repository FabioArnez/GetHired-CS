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


def ref_levels(root):
    """Reference: DFS carrying the depth; left before right keeps each level in order."""
    levels = []
    stack = [(root, 0)] if root else []
    while stack:
        node, d = stack.pop()
        if d == len(levels):
            levels.append([])
        levels[d].append(node.val)
        for child in (node.right, node.left):  # push right first so left is popped first
            if child is not None:
                stack.append((child, d + 1))
    return levels


def check(values, want):
    got = m.level_order(m.from_level_list(values))
    assert got == want, f"level_order(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([3, 9, 20, None, None, 15, 7], [[3], [9, 20], [15, 7]])
    check([1, 2, None, 3], [[1], [2], [3]])
    check([], [])


def test_single_node():
    check([42], [[42]])


def test_gaps_in_a_level():
    # The third level has holes: 4 is the left child of 2, 5 the right child of 3.
    check([1, 2, 3, 4, None, None, 5], [[1], [2, 3], [4, 5]])
    check([1, None, 2, 3, 4, None, 5], [[1], [2], [3, 4], [5]])


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(0, 50))
        values = m.to_level_list(root)
        got, want = m.level_order(root), ref_levels(root)
        assert got == want, f"level_order(from_level_list({values})) = {got}, expected {want}"


def test_wide_tree():
    # In C++ and Rust, taking nodes from the front of a vector only shows on a wide level, and after several calls.
    depth, calls = (13, 80) if langs.compiled() else (12, 1)
    n = 2**depth - 1  # a complete tree
    root = m.from_level_list(list(range(n)))
    want = [list(range(2**d - 1, 2 ** (d + 1) - 1)) for d in range(depth)]
    for _ in range(calls):
        got = m.level_order(root)
        assert got == want, f"level_order on a complete tree of {n} nodes returned the wrong levels"
