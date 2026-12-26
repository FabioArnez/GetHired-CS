import random
from collections import defaultdict

from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.randint(0, 9))  # small range: many ties in value
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(0, 9))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def ref_vertical(root):
    """Reference: bucket (row, value) pairs by column, sort each bucket."""
    buckets = defaultdict(list)
    stack = [(root, 0, 0)] if root else []
    while stack:
        node, r, c = stack.pop()
        buckets[c].append((r, node.val))
        if node.left:
            stack.append((node.left, r + 1, c - 1))
        if node.right:
            stack.append((node.right, r + 1, c + 1))
    return [[v for _, v in sorted(buckets[c])] for c in sorted(buckets)]


def check(values, want):
    got = m.vertical_order(m.from_level_list(values))
    assert got == want, f"vertical_order(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([3, 9, 20, None, None, 15, 7], [[9], [3, 15], [20], [7]])
    check([1, 2, 3, 4, 5, 6, 7], [[4], [2], [1, 5, 6], [3], [7]])
    check([1, 2, 3, 4, 6, 5, 7], [[4], [2], [1, 5, 6], [3], [7]])


def test_empty_and_single():
    check([], [])
    check([8], [[8]])


def test_same_position_ties_sorted_by_value():
    # 6 (from the left subtree) and 5 (from the right subtree) share position (2, 0):
    # order by value, not by which one a BFS or DFS meets first.
    check([1, 2, 3, None, 6, 5], [[2], [1, 5, 6], [3]])
    check([1, 2, 3, None, 5, 5], [[2], [1, 5, 5], [3]])


def test_rows_matter_more_than_traversal_order():
    # Column 0 holds 1 (row 0), 4 and 8 (row 2) and 7 (row 4). A pre-order DFS meets 7 first
    # because it sits deep in the LEFT subtree; the answer must still list it last.
    values = [1, 2, 3, 5, 4, 8, None, None, 6, None, None, None, None, None, 7]
    check(values, [[5], [2, 6], [1, 4, 8, 7], [3]])


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(0, 40))
        values = m.to_level_list(root)
        got, want = m.vertical_order(root), ref_vertical(root)
        assert got == want, f"vertical_order(from_level_list({values})) = {got}, expected {want}"
