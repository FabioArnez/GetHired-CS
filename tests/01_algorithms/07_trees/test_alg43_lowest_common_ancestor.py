import random

from gymlib.loader import load_for

m = load_for(__file__)


def all_nodes(root):
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.left, node.right) if c is not None]
    return out


def node_with(root, val):
    matches = [n for n in all_nodes(root) if n.val == val]
    assert len(matches) == 1, f"test bug: value {val} should be unique"
    return matches[0]


def path_to(root, target):
    """Root-to-target list of nodes, matching by identity."""
    stack = [(root, [root])]
    while stack:
        node, path = stack.pop()
        if node is target:
            return path
        for c in (node.left, node.right):
            if c is not None:
                stack.append((c, path + [c]))
    raise AssertionError("test bug: target not in tree")


def brute_lca(root, p, q):
    """Reference: the last node shared by the two root-to-node paths."""
    lca = None
    for a, b in zip(path_to(root, p), path_to(root, q)):
        if a is not b:
            break
        lca = a
    return lca


def random_tree(rng, n, values):
    root = m.TreeNode(rng.choice(values))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.choice(values))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def check_values(level, pv, qv, want_v):
    root = m.from_level_list(level)
    p, q, want = node_with(root, pv), node_with(root, qv), node_with(root, want_v)
    got = m.lowest_common_ancestor(root, p, q)
    got_desc = "None" if got is None else f"the node with value {got.val}"
    assert got is want, f"LCA of {pv} and {qv} in {level} should be the node {want_v}, got {got_desc}"


EXAMPLE = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]


def test_examples():
    check_values(EXAMPLE, 5, 1, 3)
    check_values(EXAMPLE, 5, 4, 5)
    check_values(EXAMPLE, 7, 7, 7)


def test_more_cases_on_the_example_tree():
    check_values(EXAMPLE, 6, 4, 5)
    check_values(EXAMPLE, 7, 8, 3)
    check_values(EXAMPLE, 0, 8, 1)
    check_values(EXAMPLE, 4, 2, 2)  # q is the ancestor this time
    check_values(EXAMPLE, 3, 8, 3)  # the root itself


def test_two_node_tree():
    check_values([1, 2], 1, 2, 1)
    check_values([1, 2], 2, 2, 2)


def test_repeated_values_compare_by_identity():
    # Every node holds the value 7: only identity tells them apart.
    root = m.from_level_list([7, 7, 7, 7, 7, 7, 7])
    left, right = root.left, root.right
    got = m.lowest_common_ancestor(root, left.left, left.right)
    assert got is left, "LCA of the two left-most leaves is the root's left child (all values equal)"
    got = m.lowest_common_ancestor(root, left.right, right.left)
    assert got is root, "LCA of leaves in different halves is the root (all values equal)"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        root = random_tree(rng, rng.randint(1, 40), values=[0, 1, 2, 3])  # lots of repeated values
        nodes = all_nodes(root)
        p, q = rng.choice(nodes), rng.choice(nodes)
        want = brute_lca(root, p, q)
        got = m.lowest_common_ancestor(root, p, q)
        assert got is want, (
            f"wrong LCA in tree {m.to_level_list(root)}: expected the node at depth "
            f"{len(path_to(root, want)) - 1}, got "
            f"{'None' if got is None else 'a different node (compare nodes with `is`, not by value)'}"
        )
