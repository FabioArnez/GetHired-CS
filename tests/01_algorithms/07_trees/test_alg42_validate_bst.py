import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def all_nodes(root):
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.left, node.right) if c is not None]
    return out


def subtree_values(node):
    return [n.val for n in all_nodes(node)]


def brute_is_bst(root):
    """Reference, straight from the definition: compare every node with its whole subtrees."""
    for node in all_nodes(root):
        if any(v >= node.val for v in subtree_values(node.left)):
            return False
        if any(v <= node.val for v in subtree_values(node.right)):
            return False
    return True


def random_bst(rng, n, lo=-30, hi=30):
    """Insert n random values into a plain (unbalanced) BST; duplicates are skipped."""
    root = None
    for v in (rng.randint(lo, hi) for _ in range(n)):
        if root is None:
            root = m.TreeNode(v)
            continue
        node = root
        while True:
            if v == node.val:
                break
            side = "left" if v < node.val else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, m.TreeNode(v))
                break
            node = child
    return root


def check(values, want):
    got = m.is_valid_bst(m.from_level_list(values))
    assert got == want, f"is_valid_bst(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([2, 1, 3], True)
    check([5, 1, 4, None, None, 3, 6], False)
    check([5, 4, 6, None, None, 3, 7], False)
    check([2, 2], False)


def test_only_comparing_with_children_is_not_enough():
    # Every parent/child pair is ordered correctly, yet deeper nodes break the ancestors' bounds.
    check([5, 4, 6, None, None, 3, 7], False)  # 3 is in the right subtree of 5
    check([10, 5, 15, 1, 12], False)  # 12 is in the left subtree of 10
    check([3, 1, 5, None, 4], False)  # 4 is in the left subtree of 3


def test_empty_single_and_duplicates():
    check([], True)
    check([1], True)
    check([1, 1], False)
    check([1, None, 1], False)
    check([2, 1, 3, None, None, 2], False)  # 2 appears again in the right subtree


def test_extreme_values():
    check([2**31 - 1], True)
    check([-(2**31), None, 2**31 - 1], True)
    check([2**31 - 1, 2**31 - 1], False)
    check([-(2**31), -(2**31)], False)


@pytest.mark.not_for("cpp", "rust", reason="the values of their nodes are 32-bit integers")
def test_values_beyond_any_fixed_bound():
    check([10**20, 10**20 - 1, 10**20 + 1], True)
    check([-(10**20), None, 10**20 - 1, -(10**20), None], False)


def test_random_against_brute_force():
    rng = random.Random(1)
    n_valid = n_invalid = 0
    for _ in range(400):
        root = random_bst(rng, rng.randint(0, 25))
        nodes = all_nodes(root)
        if nodes and rng.random() < 0.6:  # corrupt one value: often, but not always, breaks the BST
            rng.choice(nodes).val = rng.randint(-30, 30)
        values = m.to_level_list(root)
        want = brute_is_bst(root)
        got = m.is_valid_bst(root)
        assert got == want, f"is_valid_bst(from_level_list({values})) = {got}, expected {want}"
        n_valid += want
        n_invalid += not want
    assert n_valid > 50 and n_invalid > 50  # sanity check of the generator itself
