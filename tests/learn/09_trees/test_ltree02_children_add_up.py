import random

from gymlib.loader import load_for

m = load_for(__file__)


def random_shape(rng, n):
    """A random binary tree with n nodes (all values 0 for now): each new node fills a random free child slot."""
    if n == 0:
        return None, []
    root = m.TreeNode(0)
    nodes = [root]
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(0)
        setattr(parent, side, child)
        nodes.append(child)
        slots += [(child, "left"), (child, "right")]
    return root, nodes


def fill(rng, nodes):
    """Give the leaves random values and every parent the sum of its children. A child is always created after
    its parent, so going through the nodes backwards handles children first."""
    for node in reversed(nodes):
        children = [c for c in (node.left, node.right) if c is not None]
        node.val = sum(c.val for c in children) if children else rng.randint(-5, 9)


def brute(root):
    """Reference without recursion: check every node with a stack of the nodes still to visit."""
    stack = [root] if root is not None else []
    while stack:
        node = stack.pop()
        children = [c for c in (node.left, node.right) if c is not None]
        if children and node.val != sum(c.val for c in children):
            return False
        stack.extend(children)
    return True


def check(values):
    root = m.from_level_list(values)
    got = m.children_add_up(root)
    want = brute(root)
    assert got is want, f"children_add_up(from_level_list({values})) returned {got!r}, expected {want!r}"
    assert m.to_level_list(root) == m.to_level_list(m.from_level_list(values)), "the tree must not be changed"


def test_examples():
    check([10, 4, 6, 1, 3])
    check([10, 4, 6, 1, 2])
    check([9, 4, 5, None, None, 2, 2])
    check([7, None, 7, 7])
    check([5])
    check([])


def test_empty_tree_and_leaf():
    check([])
    check([0])
    check([-4])


def test_one_child_only():
    check([3, 3])
    check([3, None, 3])
    check([3, 4])
    check([3, None, 2])
    check([6, 6, None, None, 6])
    check([6, 6, None, None, 5])


def test_the_broken_node_is_deep_on_the_left_or_on_the_right():
    check([20, 12, 8, 5, 7, 3, 5, 2, 4])  # 5 is not 2 + 4, deep on the left
    check([20, 12, 8, 5, 7, 3, 5, None, None, None, None, None, None, 1, 3])  # 5 is not 1 + 3, deep on the right
    check([20, 12, 8, 5, 7, 3, 5, 2, 3, None, None, None, None, 1, 4])  # every parent adds up


def test_only_the_root_is_wrong():
    check([11, 4, 6, 1, 3])
    check([0, 4, 6])


def test_zero_and_negative_values():
    check([0, 5, -5])
    check([-3, -1, -2])
    check([0, 0, 0, 0])
    check([-3, -1, -1])


def test_random_trees_against_a_stack_walk():
    rng = random.Random(21)
    seen = set()
    for _ in range(400):
        root, nodes = random_shape(rng, rng.randint(0, 12))
        fill(rng, nodes)
        if nodes and rng.random() < 0.5:
            rng.choice(nodes).val += rng.choice([-2, -1, 1, 3])  # spoil one node (a lone leaf stays right)
        got = m.children_add_up(root)
        want = brute(root)
        seen.add(want)
        assert got is want, f"children_add_up on the tree {m.to_level_list(root)} returned {got!r}, expected {want!r}"
    assert seen == {True, False}


def test_a_large_tree():
    rng = random.Random(8)
    root, nodes = random_shape(rng, 20_000)
    fill(rng, nodes)
    assert m.children_add_up(root) is True, "a tree of 20000 nodes in which every parent adds up: expected True"
    parents = [n for n in nodes if n.left is not None or n.right is not None]
    parents[-1].val += 1  # the parent that was created last: far from the root
    assert m.children_add_up(root) is False, "the same tree with one parent spoiled far from the root: expected False"
