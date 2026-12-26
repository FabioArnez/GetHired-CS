import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n, values):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.choice(values))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.choice(values))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def nodes_of(root):
    """All the nodes of the tree, found with a stack of the nodes still to visit."""
    out, stack = [], [root] if root is not None else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack.extend(c for c in (node.left, node.right) if c is not None)
    return out


def brute(root):
    """Reference without recursion: add up everything below every node from scratch."""
    return sum(1 for node in nodes_of(root) if node.val == sum(x.val for x in nodes_of(node)) - node.val)


def check(values):
    root = m.from_level_list(values)
    got = m.equal_to_sum_below(root)
    want = brute(root)
    assert got == want, f"equal_to_sum_below(from_level_list({values})) returned {got!r}, expected {want!r}"
    assert m.to_level_list(root) == m.to_level_list(m.from_level_list(values)), "the tree must not be changed"


def test_examples():
    check([12, 3, 6, 1, 2])
    check([9, 3, 6, 1, 2])
    check([5, 0, 5])
    check([])


def test_a_leaf_counts_only_when_it_holds_zero():
    check([0])
    check([4])
    check([])


def test_the_whole_subtree_counts_not_only_the_children():
    # 10 = 4 + 6 is the sum of its children, but 1 and 3 lie below it as well
    check([10, 4, 6, 1, 3])
    check([14, 4, 6, 1, 3])


def test_a_missing_child_adds_nothing():
    check([5, 5])
    check([5, None, 5])
    check([8, 4, None, 2, None, 2])


def test_the_count_does_not_leak_into_the_sums():
    # three nodes qualify; a call that returns the count, or adds it to the sum, goes wrong further up
    check([6, 2, 2, 0, 2])
    check([0, 0, 0, 0, 0, 0, 0])


def test_negative_values():
    check([-6, -1, -5])
    check([0, 4, -4])
    check([3, 5, -2, 4, 1])


def test_two_calls_do_not_share_the_count():
    first, second = m.from_level_list([0]), m.from_level_list([12, 3, 6, 1, 2])
    results = [m.equal_to_sum_below(first), m.equal_to_sum_below(second), m.equal_to_sum_below(first)]
    assert results == [1, 2, 1], f"three calls, on a tree with 1, 2 and 1 such nodes, returned {results}, expected [1, 2, 1]"


def test_random_trees_against_adding_up_from_scratch():
    rng = random.Random(71)
    for _ in range(400):
        root = random_tree(rng, rng.randint(1, 10), [-2, -1, 0, 0, 1, 2, 3])
        got = m.equal_to_sum_below(root)
        want = brute(root)
        assert got == want, f"equal_to_sum_below on the tree {m.to_level_list(root)} returned {got!r}, expected {want!r}"


def test_large_tree_and_a_path():
    path = None
    for _ in range(400):  # 400 zeros in one long path: every node is equal to the sum below it
        path = m.TreeNode(0, path)
    got = m.equal_to_sum_below(path)
    assert got == 400, f"a path of 400 zeros: every node counts, expected 400, got {got!r}"
    if langs.compiled():  # long enough for the time to show whether every subtree is added up again and again
        for _ in range(3600):
            path = m.TreeNode(0, path)
        for _ in range(15):
            got = m.equal_to_sum_below(path)
            assert got == 4000, f"a path of 4000 zeros: every node counts, expected 4000, got {got!r}"
    big = random_tree(random.Random(72), 1500, [-1, 0, 1])
    got = m.equal_to_sum_below(big)
    want = brute(big)
    assert got == want, f"on a random tree of 1500 nodes: returned {got!r}, expected {want!r}"
