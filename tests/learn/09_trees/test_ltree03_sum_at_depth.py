import random

from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.randint(-9, 9))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(-9, 9))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def brute(root, d):
    """Reference: a depth-first walk with a stack of (node, depth) pairs."""
    total, stack = 0, [(root, 0)] if root is not None else []
    while stack:
        node, depth = stack.pop()
        if depth == d:
            total += node.val
        for child in (node.left, node.right):
            if child is not None:
                stack.append((child, depth + 1))
    return total


def check(values, d):
    root = m.from_level_list(values)
    got = m.sum_at_depth(root, d)
    want = brute(root, d)
    assert got == want, f"sum_at_depth(from_level_list({values}), {d}) returned {got!r}, expected {want!r}"


def test_examples():
    for d in range(4):
        check([6, 2, 7, 9, 4, None, 5], d)
    check([], 0)


def test_root_only():
    check([5], 0)
    check([5], 1)
    check([], 3)


def test_depth_below_the_tree_gives_zero():
    check([1, 2, 3], 1)
    check([1, 2, 3], 2)
    check([1, 2, 3], 7)


def test_levels_with_missing_children():
    values = [1, 2, 3, None, 4, 5, None, None, 6]
    for d in range(5):
        check(values, d)


def test_negative_values():
    check([-3, -1, 4, 2, -2], 1)
    check([-3, -1, 4, 2, -2], 2)


def test_random_trees_against_a_depth_first_walk():
    rng = random.Random(31)
    for _ in range(300):
        root = random_tree(rng, rng.randint(0, 14))
        d = rng.randint(0, 5)
        got = m.sum_at_depth(root, d)
        want = brute(root, d)
        assert got == want, f"sum_at_depth on the tree {m.to_level_list(root)} with d = {d} returned {got!r}, expected {want!r}"


def test_large_full_tree():
    n = 2**15 - 1  # 15 full levels; level d holds the values 2**d .. 2**(d + 1) - 1
    root = m.from_level_list(list(range(1, n + 1)))
    for d in (0, 9, 14):
        want = sum(range(2**d, 2 ** (d + 1)))
        got = m.sum_at_depth(root, d)
        assert got == want, f"a full tree of {n} nodes holding 1..{n} level by level, d = {d}: returned {got!r}, expected {want!r}"
    assert m.sum_at_depth(root, 15) == 0, "the tree has 15 levels (depths 0 to 14): depth 15 holds nothing, expected 0"
