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


def mirrored_copy(node):
    """Reference: a NEW tree that is the mirror image of `node` (the input is not touched)."""
    if node is None:
        return None
    return m.TreeNode(node.val, mirrored_copy(node.right), mirrored_copy(node.left))


def check(values, want):
    got = m.to_level_list(m.invert_tree(m.from_level_list(values)))
    assert got == want, f"invert_tree(from_level_list({values})) gives {got}, expected {want}"


def test_examples():
    check([4, 2, 7, 1, 3, 6, 9], [4, 7, 2, 9, 6, 3, 1])
    check([1, 2, None, 3], [1, None, 2, None, 3])
    got = m.invert_tree(m.from_level_list([]))
    assert got is None, f"invert_tree(None) should return None, got {got!r}"


def test_small_trees():
    check([1], [1])
    check([2, 1, 3], [2, 3, 1])
    check([1, None, 2], [1, 2])


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(1, 40))
        values = m.to_level_list(root)
        want = m.to_level_list(mirrored_copy(root))
        got = m.to_level_list(m.invert_tree(root))
        assert got == want, f"invert_tree(from_level_list({values})) gives {got}, expected {want}"


def test_inverting_twice_gives_back_the_tree():
    rng = random.Random(2)
    for _ in range(50):
        root = random_tree(rng, rng.randint(1, 30))
        values = m.to_level_list(root)
        got = m.to_level_list(m.invert_tree(m.invert_tree(root)))
        assert got == values, f"inverting {values} twice gives {got}, expected the original tree"
