import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def reference_flatten(xs, depth=10**9):
    if depth == 0:
        return list(xs)
    out = []
    for x in xs:
        out.extend(reference_flatten(x, depth - 1) if isinstance(x, list) else [x])
    return out


def random_nested(rng, depth=0):
    out = []
    for _ in range(rng.randint(0, 4)):
        r = rng.random()
        if r < 0.35 and depth < 5:
            out.append(random_nested(rng, depth + 1))
        elif r < 0.45:
            out.append(rng.choice(["s", "ab", (1, 2), None, {"k": 1}]))
        else:
            out.append(rng.randint(0, 99))
    return out


def test_flatten_examples():
    assert m.flatten([1, [2, [3, [4]], 5], [], "ab"]) == [1, 2, 3, 4, 5, "ab"]
    assert m.flatten([]) == []
    assert m.flatten([[], [[]], [[[]]]]) == []


def test_non_lists_are_items():
    nested = [["ab", ("c", "d")], {"k": [1, 2]}, None, [[0]]]
    got = m.flatten(nested)
    assert got == ["ab", ("c", "d"), {"k": [1, 2]}, None, 0], (
        f"got {got}: only lists are containers; strings, tuples and dicts are items"
    )


def test_flatten_does_not_modify_input():
    nested = [1, [2, [3]], [4]]
    before = copy.deepcopy(nested)
    m.flatten(nested)
    assert nested == before, f"input was modified: {nested}"


def test_iter_flatten_examples():
    assert list(m.iter_flatten([[1, (2, 3)], [[[4]]]])) == [1, (2, 3), 4]
    assert list(m.iter_flatten([])) == []


def test_iter_flatten_is_lazy():
    class Bomb(list):
        def __iter__(self):
            raise AssertionError(
                "iter_flatten looked ahead: a generator should only do work when the next item is requested"
            )

    g = m.iter_flatten([1, [2], Bomb([3])])
    assert iter(g) is g, "iter_flatten must return an iterator (a generator), not a list"
    assert next(g) == 1
    assert next(g) == 2


def test_flatten_depth_examples():
    assert m.flatten_depth([1, [2, [3, [4]]]], 1) == [1, 2, [3, [4]]]
    assert m.flatten_depth([1, [2, [3, [4]]]], 2) == [1, 2, 3, [4]]
    assert m.flatten_depth([1, [2, [3, [4]]]], 10) == [1, 2, 3, 4]


def test_flatten_depth_zero_is_shallow_copy():
    inner = [2, 3]
    nested = [1, inner]
    got = m.flatten_depth(nested, 0)
    assert got == nested, f"depth 0 keeps the structure, got {got}"
    assert got is not nested, "depth 0 must return a NEW list (shallow copy)"
    assert got[1] is inner, "a shallow copy keeps the same inner objects"


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(300):
        nested = random_nested(rng)
        want = reference_flatten(nested)
        got = m.flatten(nested)
        assert got == want, f"flatten({nested}) = {got}, expected {want}"
        got = list(m.iter_flatten(nested))
        assert got == want, f"iter_flatten({nested}) gave {got}, expected {want}"
        d = rng.randint(0, 4)
        got = m.flatten_depth(nested, d)
        want = reference_flatten(nested, d)
        assert got == want, f"flatten_depth({nested}, {d}) = {got}, expected {want}"
