import random

from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n):
    """A random binary tree with n >= 1 nodes: each new node fills a random free child slot."""
    root = m.TreeNode(rng.randint(-9, 9))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(-9, 9))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def brute(root):
    """Reference: build the levels one after the other as plain lists and take the first node of the last one."""
    level = [root]
    while True:
        below = [c for node in level for c in (node.left, node.right) if c is not None]
        if not below:
            return level[0].val
        level = below


def check(values):
    root = m.from_level_list(values)
    got = m.deepest_leftmost(root)
    want = brute(root)
    assert got == want, f"deepest_leftmost(from_level_list({values})) returned {got!r}, expected {want!r}"
    assert m.to_level_list(root) == m.to_level_list(m.from_level_list(values)), "the tree must not be changed"


def test_examples():
    check([6, 2, 7, 9, 4, None, 5])
    check([1, 2, 3, None, 4, 5])
    check([1, 2, 3, None, None, 5, 6, 7])
    check([8])


def test_single_node_and_two_levels():
    check([3])
    check([3, 1])
    check([3, None, 1])
    check([3, 1, 2])


def test_answer_is_a_right_child():
    check([1, 2, 3, None, 4, 5])
    check([1, None, 2, None, 3])


def test_lowest_level_is_under_the_right_subtree():
    check([1, 2, 3, None, None, 5, 6, 7])
    check([1, 2, 3, 4, None, None, 6, None, None, 7, 8])


def test_several_nodes_on_the_lowest_level():
    check([1, 2, 3, 4, 5, 6, 7])
    check([1, 2, 3, None, 5, 6, 7])
    check([5, 5, 5, 4, 3, 2, 1])


def test_random_trees_against_level_lists():
    rng = random.Random(41)
    for _ in range(400):
        root = random_tree(rng, rng.randint(1, 14))
        got = m.deepest_leftmost(root)
        want = brute(root)
        assert got == want, f"deepest_leftmost on the tree {m.to_level_list(root)} returned {got!r}, expected {want!r}"


def test_a_path_and_a_large_tree():
    path = m.TreeNode(0)
    node = path
    for i in range(1, 400):  # a zig-zag path of 400 nodes: the lowest level is the last node alone
        child = m.TreeNode(i)
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    got = m.deepest_leftmost(path)
    assert got == 399, f"a path of 400 nodes holding 0..399 from the top: expected 399, got {got!r}"
    n = 2**15 + 20  # 15 full levels and 21 nodes on a 16th: the first of those holds 2**15
    root = m.from_level_list(list(range(1, n + 1)))
    got = m.deepest_leftmost(root)
    assert got == 2**15, f"a tree of {n} nodes holding 1..{n} level by level: expected {2**15}, got {got!r}"
