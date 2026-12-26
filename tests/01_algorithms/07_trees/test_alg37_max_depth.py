import random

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


def ref_depth(root):
    """Iterative reference: a stack of (node, depth) pairs."""
    best, stack = 0, [(root, 1)] if root else []
    while stack:
        node, d = stack.pop()
        best = max(best, d)
        for child in (node.left, node.right):
            if child is not None:
                stack.append((child, d + 1))
    return best


def check(values, want):
    got = m.max_depth(m.from_level_list(values))
    assert got == want, f"max_depth(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([3, 9, 20, None, None, 15, 7], 3)
    check([1, None, 2], 2)
    check([], 0)


def test_single_node():
    check([7], 1)


def test_deepest_leaf_is_on_the_right():
    # 1 -> 3 -> 4 -> 5 on the right side, the left side stops at 2.
    check([1, 2, 3, None, None, 4, None, 5], 4)


def test_skewed_chain():
    root = node = m.TreeNode(0)
    for i in range(1, 300):  # zig-zag chain of 300 nodes
        child = m.TreeNode(i)
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    got = m.max_depth(root)
    assert got == 300, f"a chain of 300 nodes has depth 300, got {got}"


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(0, 40))
        values = m.to_level_list(root)
        got, want = m.max_depth(root), ref_depth(root)
        assert got == want, f"max_depth(from_level_list({values})) = {got}, expected {want}"
