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


class CountingNode(m.TreeNode):
    """A tree node that counts how often the value of any node is read."""

    looks = 0

    def __getattribute__(self, name):
        if name == "val":
            CountingNode.looks += 1
        return object.__getattribute__(self, name)


def nodes_of(root):
    """All the nodes of the tree, found with a stack of the nodes still to visit."""
    out, stack = [], [root] if root is not None else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack.extend(c for c in (node.left, node.right) if c is not None)
    return out


def brute(root):
    """Reference without recursion: list every subtree in full and keep the size of the largest even one."""
    best = 0
    for top in nodes_of(root):
        below = nodes_of(top)
        if all(node.val % 2 == 0 for node in below):
            best = max(best, len(below))
    return best


def check(values):
    root = m.from_level_list(values)
    got = m.largest_even_subtree(root)
    want = brute(root)
    assert got == want, f"largest_even_subtree(from_level_list({values})) returned {got!r}, expected {want!r}"
    assert m.to_level_list(root) == m.to_level_list(m.from_level_list(values)), "the tree must not be changed"


def test_examples():
    check([3, 4, 6, 2, 8, None, 5])
    check([2, 4, 6])
    check([2, 1, None, 4, 6])
    check([7, 5, 9])
    check([])


def test_single_nodes():
    check([4])
    check([5])
    check([0])


def test_the_best_subtree_lies_below_an_odd_node():
    check([1, 3, 5, 2, 4])
    check([1, 3, None, 5, None, 2, 4])
    check([2, 1, 4, 6, 8, None, None, 10])


def test_an_odd_value_far_below_spoils_everything_above_it():
    check([2, 4, 6, 8, 10, None, None, 1])
    check([2, 4, None, 6, None, 7])


def test_a_small_subtree_beside_a_large_one():
    # the leaf 6 has to hand up its own size, 1, and not the record that was set in the larger subtree on the left
    check([2, 4, 6, 8, 10])
    check([2, 4, 6, 8, 10, 1])


def test_missing_children_do_no_harm():
    check([2, 4])
    check([2, None, 4, None, 6])


def test_negative_values():
    check([-2, -4, -6])
    check([-1, -4, -2, 0])
    check([-2, -3, 4])


def test_two_calls_do_not_share_the_record():
    big, small = m.from_level_list([2, 4, 6]), m.from_level_list([1, 2])
    results = [m.largest_even_subtree(big), m.largest_even_subtree(small)]
    assert results == [3, 1], f"a call on [2, 4, 6] and then one on [1, 2] returned {results}, expected [3, 1]"


def test_random_trees_against_listing_every_subtree():
    rng = random.Random(81)
    for _ in range(400):
        root = random_tree(rng, rng.randint(0, 12), [-4, -3, 0, 2, 4, 6, 8, 7])
        got = m.largest_even_subtree(root)
        want = brute(root)
        assert got == want, f"largest_even_subtree on the tree {m.to_level_list(root)} returned {got!r}, expected {want!r}"


def test_a_long_path_is_walked_once():
    if langs.compiled():  # the reads of a compiled answer cannot be counted: a longer path, where the time shows them
        n = 4000
        path = None
        for i in range(n):
            path = m.TreeNode(2 * i, path) if i % 2 else m.TreeNode(2 * i, None, path)
        for _ in range(15):
            got = m.largest_even_subtree(path)
            assert got == n, f"a path of {n} even values is one all-even subtree: expected {n}, got {got!r}"
        return
    n = 500
    path = None
    for i in range(n):  # a path of even values, with links to the left and to the right in turn
        path = CountingNode(2 * i, path) if i % 2 else CountingNode(2 * i, None, path)
    CountingNode.looks = 0
    got = m.largest_even_subtree(path)
    looks = CountingNode.looks
    assert got == n, f"a path of {n} even values is one all-even subtree: expected {n}, got {got!r}"
    # one walk reads each value a few times; checking every subtree from scratch reads about n * n / 2 = 125 000
    assert looks <= 10 * n, (
        f"read node values {looks} times in a path of {n} nodes: each subtree was looked at again and again. "
        f"Let every call return what its parent needs (expected at most {10 * n} reads)"
    )
