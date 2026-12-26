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


def brute(values, lo, hi):
    return sum(v for v in values if lo <= v <= hi)


def check(order, lo, hi):
    root = build(order)
    got = m.range_sum(root, lo, hi)
    want = brute(order, lo, hi)
    assert got == want, f"range_sum(tree, {lo}, {hi}) returned {got!r}, expected {want!r}; values inserted in the order {order}"
    assert m.to_level_list(root) == m.to_level_list(build(order)), "the tree must not be changed"


def test_examples():
    tree = m.from_level_list([8, 3, 10, 1, 6, None, 14])
    for lo, hi, want in [(3, 8, 17), (4, 5, 0), (9, 100, 24), (6, 6, 6)]:
        got = m.range_sum(tree, lo, hi)
        assert got == want, f"range_sum(from_level_list([8, 3, 10, 1, 6, None, 14]), {lo}, {hi}) returned {got!r}, expected {want!r}"
    assert m.range_sum(None, 1, 9) == 0, "an empty tree holds no value: expected 0"


def test_whole_tree_and_nothing():
    check([8, 3, 10, 1, 6, 14], -100, 100)
    check([8, 3, 10, 1, 6, 14], 15, 100)
    check([8, 3, 10, 1, 6, 14], -100, 0)
    check([8, 3, 10, 1, 6, 14], 11, 13)


def test_both_ends_are_included():
    check([8, 3, 10, 1, 6, 14], 3, 10)
    check([8, 3, 10, 1, 6, 14], 4, 9)
    check([8, 3, 10, 1, 6, 14], 1, 1)
    check([8, 3, 10, 1, 6, 14], 14, 14)


def test_range_on_one_side_of_the_root():
    check([8, 3, 10, 1, 6, 14], 1, 6)
    check([8, 3, 10, 1, 6, 14], 9, 14)
    check([20, 2, 9, 7, 30, 25, 40], 21, 35)


def test_empty_range_single_node_and_empty_tree():
    check([8, 3, 10, 1, 6, 14], 9, 2)  # lo > hi: nothing lies in the range
    check([5], 5, 5)
    check([5], 6, 9)
    check([5], 0, 4)
    assert m.range_sum(None, -3, 3) == 0, "an empty tree holds no value: expected 0"


def test_paths_and_negative_values():
    check([1, 2, 3, 4, 5], 2, 4)
    check([5, 4, 3, 2, 1], 2, 4)
    check([-4, -9, 0, -6], -7, -1)
    check([-4, -9, 0, -6], -9, 0)


def test_random_trees_against_a_plain_sum():
    rng = random.Random(61)
    for _ in range(400):
        order = rng.sample(range(-20, 21), rng.randint(1, 12))
        lo = rng.randint(-23, 23)
        hi = lo + rng.randint(-2, 15)
        check(order, lo, hi)


def balanced_plain(sorted_values, lo, hi):
    """The same tree as `balanced` builds, made of ordinary nodes."""
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return m.TreeNode(sorted_values[mid], balanced_plain(sorted_values, lo, mid), balanced_plain(sorted_values, mid + 1, hi))


def check_the_time_on_a_large_tree():
    """For compiled answers, whose reads cannot be counted: the fastest of five equal calls, on a tree of 131071 nodes."""
    n = 2**17 - 1
    root = balanced_plain(list(range(n)), 0, n)
    for lo, hi in [(50_001, 50_009), (n - 5, n + 5), (3, 8)]:
        want = sum(range(lo, min(hi, n - 1) + 1))
        times = []
        for _ in range(5):
            start = time.perf_counter()  # without the time that it takes to hand over the tree
            got = m.range_sum(root, lo, hi)
            times.append(1e6 * (time.perf_counter() - start))
            assert got == want, f"range_sum in a balanced tree of 0..{n - 1}, range {lo}..{hi}: returned {got!r}, expected {want!r}"
        # two paths of 17 nodes and the values in the range take about 1 microsecond; a walk of the whole tree, more than 200.
        # Cutting off only one side of the range still walks half of the tree, or all of it, for one of the three ranges.
        assert min(times) <= 50, (
            f"too slow: range_sum(tree, {lo}, {hi}) took {min(times) / 1000:.2f} ms in a balanced tree of {n} nodes with 17 "
            "levels: skip every subtree that cannot hold a value of the range (expected at most 0.05 ms)"
        )


def test_large_balanced_tree_skips_what_lies_outside_the_range():
    if langs.compiled():
        return check_the_time_on_a_large_tree()
    n = 2**15 - 1
    values = list(range(n))  # 0, 1, ..., n - 1: the sum of lo..hi is known without a loop
    root = balanced(values, 0, n)
    rng = random.Random(62)
    for _ in range(300):
        lo = rng.randint(0, n - 20)
        hi = lo + rng.randint(0, 8)
        want = (lo + hi) * (hi - lo + 1) // 2
        CountingNode.looks = 0
        got = m.range_sum(root, lo, hi)
        looks = CountingNode.looks
        assert got == want, f"range_sum in a balanced tree of 0..{n - 1}, range {lo}..{hi}: returned {got!r}, expected {want!r}"
        # two paths of 15 nodes and at most 9 values in the range, each read a few times, stay far below 600;
        # a walk of the whole tree reads 32767 values
        assert looks <= 600, (
            f"range_sum(tree, {lo}, {hi}) read node values {looks} times in a balanced tree of {n} nodes with 15 "
            "levels: skip every subtree that cannot hold a value of the range (expected at most 600 reads)"
        )
