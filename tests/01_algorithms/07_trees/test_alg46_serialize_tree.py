import random
from contextlib import contextmanager

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


@contextmanager
def helpers_disabled():
    """While the functions under test run, the given level-list helpers raise."""
    saved = m.from_level_list, m.to_level_list

    def banned(*args, **kwargs):
        raise AssertionError(
            "serialize/deserialize must not call from_level_list/to_level_list: design your own format"
        )

    m.from_level_list = m.to_level_list = banned
    try:
        yield
    finally:
        m.from_level_list, m.to_level_list = saved


def ser(root):
    with helpers_disabled():
        s = m.serialize(root)
    assert isinstance(s, str), f"serialize must return a str, got {type(s).__name__}"
    return s


def deser(s):
    with helpers_disabled():
        return m.deserialize(s)


def random_tree(rng, n, lo=-1000, hi=1000):
    if n == 0:
        return None
    root = m.TreeNode(rng.randint(lo, hi))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(lo, hi))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def check_round_trip(root):
    want = m.to_level_list(root)
    s = ser(root)
    got = m.to_level_list(deser(s))
    assert got == want, f"round trip of {want} via {s[:200]!r} gives {got}"


def test_examples():
    check_round_trip(m.from_level_list([1, 2, 3, None, None, 4, 5]))
    got = deser(ser(None))
    assert got is None, f"deserialize(serialize(None)) should be None, got {got!r}"


def test_single_node_and_small_shapes():
    for values in ([0], [1, 2], [1, None, 2], [1, 2, 3], [1, None, 2, 3], [1, 2, None, None, 3]):
        check_round_trip(m.from_level_list(values))


def test_mirror_shapes_get_different_strings():
    a, b = ser(m.from_level_list([1, 2])), ser(m.from_level_list([1, None, 2]))
    assert a != b, f"[1, 2] and [1, None, 2] are different trees but both serialize to {a!r}"


def test_negative_multi_digit_and_repeated_values():
    check_round_trip(m.from_level_list([-1, -22, 333, None, 2**31 - 1, -(2**31), 0]))
    check_round_trip(m.from_level_list([5, 5, 5, 5, None, None, 5]))
    check_round_trip(m.from_level_list([-7, None, -7, None, -7]))


@pytest.mark.not_for("cpp", "rust", reason="the values of their nodes are 32-bit integers")
def test_values_beyond_any_fixed_size():
    check_round_trip(m.from_level_list([-1, -22, 333, None, 10**12, -(10**15), 0]))


def test_random_round_trips():
    rng = random.Random(1)
    for _ in range(200):
        check_round_trip(random_tree(rng, rng.randint(0, 40)))


def test_the_string_is_self_contained():
    # Serialize several trees, then destroy the originals, then decode in reverse order.
    # Works only if all the information is in the string (no globals, caches, ids).
    rng = random.Random(2)
    trees = [random_tree(rng, rng.randint(0, 15)) for _ in range(20)]
    wants = [m.to_level_list(t) for t in trees]
    strings = [ser(t) for t in trees]
    for t in trees:
        if t is not None:
            t.val, t.left, t.right = 999_999, None, None
    for i in reversed(range(len(trees))):
        got = m.to_level_list(deser(strings[i]))
        assert got == wants[i], f"deserialize({strings[i]!r}) gives {got}, expected {wants[i]}"


def test_deep_and_large_trees():
    root = node = m.TreeNode(0)
    for i in range(1, 450):  # a zig-zag chain of depth 450
        child = m.TreeNode(-i)
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    check_round_trip(root)
    check_round_trip(random_tree(random.Random(3), 10_000))


def test_long_text():
    # 10,000 nodes with long numbers give about 140,000 characters. Cutting the front off the text for every token,
    # or joining the texts of the subtrees again at every level, copies most of it thousands of times.
    root = random_tree(random.Random(4), 10_000, -(2**31), 2**31 - 1)
    for _ in range(5 if langs.compiled() else 1):
        check_round_trip(root)
