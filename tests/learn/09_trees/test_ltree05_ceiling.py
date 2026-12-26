import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def build(values):
    """A binary search tree: the values are inserted one after the other, in the order given."""
    root = None
    for v in values:
        new = m.TreeNode(v)
        if root is None:
            root = new
            continue
        node = root
        while True:
            side = "left" if v < node.val else "right"
            below = getattr(node, side)
            if below is None:
                setattr(node, side, new)
                break
            node = below
    return root


class CountingNode(m.TreeNode):
    """A tree node that counts how often the value of any node is read."""

    looks = 0

    def __getattribute__(self, name):
        if name == "val":
            CountingNode.looks += 1
        return object.__getattribute__(self, name)


def balanced(sorted_values, lo, hi):
    """A balanced search tree of sorted_values[lo:hi] made of counting nodes: the middle value on top."""
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return CountingNode(sorted_values[mid], balanced(sorted_values, lo, mid), balanced(sorted_values, mid + 1, hi))


def brute(values, x):
    return min((v for v in values if v >= x), default=None)


def check(order, x):
    root = build(order)
    got = m.ceiling(root, x)
    want = brute(order, x)
    assert got == want, f"ceiling(tree, {x}) returned {got!r}, expected {want!r}; values inserted in the order {order}"


def test_examples():
    tree = m.from_level_list([8, 3, 10, 1, 6, None, 14])
    for x, want in [(4, 6), (6, 6), (9, 10), (0, 1), (15, None)]:
        got = m.ceiling(tree, x)
        assert got == want, f"ceiling(from_level_list([8, 3, 10, 1, 6, None, 14]), {x}) returned {got!r}, expected {want!r}"
    assert m.ceiling(None, 5) is None, "an empty tree has no ceiling for any x: expected None"


def test_value_in_the_tree_is_its_own_ceiling():
    for x in [8, 3, 10, 1, 6, 14]:
        check([8, 3, 10, 1, 6, 14], x)


def test_x_below_all_values_and_above_all_values():
    check([8, 3, 10, 1, 6, 14], -5)
    check([8, 3, 10, 1, 6, 14], 14)
    check([8, 3, 10, 1, 6, 14], 100)


def test_better_candidate_deeper_down():
    # for x = 4 the candidates on the way down are 8 and then 6; for x = 5 they are 20, 9 and then 7
    check([8, 3, 10, 1, 6, 14], 4)
    check([20, 2, 9, 7, 30], 5)


def test_single_node_and_empty_tree():
    check([5], 5)
    check([5], 4)
    check([5], 6)
    assert m.ceiling(None, 0) is None, "an empty tree has no ceiling for any x: expected None"


def test_paths_and_negative_values():
    check([1, 2, 3, 4, 5], 3)  # a path of right links
    check([5, 4, 3, 2, 1], 3)  # a path of left links
    check([5, 4, 3, 2, 1], 0)
    check([-4, -9, 0, -6], -5)
    check([-4, -9, 0, -6], -8)


def test_random_trees_against_min():
    rng = random.Random(51)
    for _ in range(400):
        order = rng.sample(range(-20, 21), rng.randint(1, 12))
        x = rng.randint(-23, 23)
        check(order, x)


def balanced_plain(sorted_values, lo, hi):
    """The same tree as `balanced` builds, made of ordinary nodes."""
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return m.TreeNode(sorted_values[mid], balanced_plain(sorted_values, lo, mid), balanced_plain(sorted_values, mid + 1, hi))


def check_the_time_on_a_large_tree():
    """For compiled answers, whose reads cannot be counted: the fastest of five equal calls, on a tree of 131071 nodes."""
    n = 2**17 - 1
    values = list(range(0, 3 * n, 3))
    root = balanced_plain(values, 0, n)
    for x in [100_000, 3 * n]:
        want = (x + 2) // 3 * 3 if x <= values[-1] else None
        times = []
        for _ in range(5):
            start = time.perf_counter()  # without the time that it takes to hand over the tree
            got = m.ceiling(root, x)
            times.append(1e6 * (time.perf_counter() - start))
            assert got == want, f"ceiling in a balanced tree of the multiples of 3 below {3 * n}, x = {x}: returned {got!r}, expected {want!r}"
        # one path of 17 nodes takes less than 2 microseconds; a walk of the whole tree takes more than 250
        assert min(times) <= 50, (
            f"too slow: ceiling(tree, {x}) took {min(times) / 1000:.2f} ms in a balanced tree of {n} nodes with 17 levels: "
            "follow one path down from the root (expected at most 0.05 ms)"
        )


def test_large_balanced_tree_one_path_per_call():
    if langs.compiled():
        return check_the_time_on_a_large_tree()
    n = 2**15 - 1
    values = list(range(0, 3 * n, 3))  # 0, 3, 6, ...: the ceiling of x is x rounded up to a multiple of 3
    root = balanced(values, 0, n)
    rng = random.Random(52)
    for _ in range(300):
        x = rng.randint(-10, 3 * n + 10)
        want = (x + 2) // 3 * 3 if x <= values[-1] else None
        want = max(want, 0) if want is not None else None
        CountingNode.looks = 0
        got = m.ceiling(root, x)
        looks = CountingNode.looks
        assert got == want, f"ceiling in a balanced tree of the multiples of 3 below {3 * n}, x = {x}: returned {got!r}, expected {want!r}"
        # one path of 15 nodes, each value read a few times, stays far below 200; a walk of the whole tree reads 32767
        assert looks <= 200, (
            f"ceiling(tree, {x}) read node values {looks} times in a balanced tree of {n} nodes with 15 levels: "
            "follow one path down from the root (expected at most 200 reads)"
        )
