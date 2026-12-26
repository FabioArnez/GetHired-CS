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


def brute(root):
    """Reference without recursion: look at every node with a stack of the nodes still to visit."""
    found, stack = 0, [root] if root is not None else []
    while stack:
        node = stack.pop()
        children = [c for c in (node.left, node.right) if c is not None]
        if len(children) == 1:
            found += 1
        stack.extend(children)
    return found


def check(values):
    root = m.from_level_list(values)
    got = m.one_child_nodes(root)
    want = brute(root)
    assert got == want, f"one_child_nodes(from_level_list({values})) returned {got!r}, expected {want!r}"
    assert m.to_level_list(root) == m.to_level_list(m.from_level_list(values)), "the tree must not be changed"


def test_examples():
    check([5, 9, 2, 4, None, None, 6])
    check([1, 2, 3])
    check([1, None, 2, None, 3])
    check([])


def test_empty_tree_and_single_node():
    check([])
    check([7])


def test_only_left_or_only_right_child():
    check([1, 2])
    check([1, None, 2])
    check([4, 2, None, 1])


def test_full_nodes_and_leaves_do_not_count():
    check([1, 2, 3, 4, 5, 6, 7])
    check([1, 2, 3, 4, 5])


def test_a_child_that_is_a_leaf_is_still_a_child():
    # the subtree of 2 contains no node with one child, yet 1 itself has exactly one child
    check([1, 2, None, 3, 4])


def test_random_trees_against_a_stack_walk():
    rng = random.Random(11)
    for _ in range(300):
        root = random_tree(rng, rng.randint(0, 14))
        got = m.one_child_nodes(root)
        want = brute(root)
        assert got == want, f"one_child_nodes on the tree {m.to_level_list(root)} returned {got!r}, expected {want!r}"


def test_a_path_and_a_large_tree():
    path = m.TreeNode(0)
    node = path
    for i in range(1, 400):  # 400 nodes in a zig-zag path: all but the last have exactly one child
        child = m.TreeNode(i)
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    got = m.one_child_nodes(path)
    assert got == 399, f"a path of 400 nodes has 399 nodes with one child, got {got!r}"
    big = random_tree(random.Random(5), 20_000)
    got = m.one_child_nodes(big)
    want = brute(big)
    assert got == want, f"on a random tree of 20000 nodes: returned {got!r}, expected {want!r}"
