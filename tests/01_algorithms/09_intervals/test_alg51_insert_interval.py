import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def ref_insert(intervals, new):
    """Reference: append, sort, merge (closed intervals)."""
    merged = []
    for s, e in sorted([list(iv) for iv in intervals] + [list(new)]):
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged


def check(intervals, new, want=None):
    if want is None:
        want = ref_insert(intervals, new)
    got = m.insert(copy.deepcopy(intervals), list(new))
    got = [list(iv) for iv in got]
    assert got == want, f"insert({intervals}, {new}) = {got}, expected {want}"


def random_disjoint(rng, k, lo=0, hi=40):
    """k sorted, disjoint closed intervals with gaps of at least one between them."""
    points = sorted(rng.sample(range(lo, hi), 2 * k))
    return [[points[2 * i], points[2 * i + 1]] for i in range(k)]


def test_examples():
    check([[1, 3], [6, 9]], [2, 5], [[1, 5], [6, 9]])
    check([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8], [[1, 2], [3, 10], [12, 16]])
    check([], [5, 7], [[5, 7]])
    check([[1, 5]], [2, 3], [[1, 5]])


def test_new_interval_at_the_ends():
    check([[3, 5], [7, 9]], [0, 1], [[0, 1], [3, 5], [7, 9]])
    check([[3, 5], [7, 9]], [11, 12], [[3, 5], [7, 9], [11, 12]])
    check([[3, 5], [7, 9]], [6, 6], [[3, 5], [6, 6], [7, 9]])


def test_touching_merges():
    check([[1, 2], [4, 5]], [2, 4], [[1, 5]])
    check([[1, 2], [4, 5]], [5, 8], [[1, 2], [4, 8]])
    check([[1, 2], [4, 5]], [0, 1], [[0, 2], [4, 5]])


def test_new_interval_covers_everything():
    check([[1, 2], [3, 4], [5, 6]], [0, 10], [[0, 10]])


def test_inputs_are_not_modified():
    intervals, new = [[1, 3], [6, 9]], [2, 5]
    before, new_before = copy.deepcopy(intervals), list(new)
    m.insert(intervals, new)
    assert intervals == before and new == new_before, (
        f"insert() modified its inputs: {before}, {new_before} became {intervals}, {new}"
    )


def test_output_does_not_alias_the_input():
    intervals = [[1, 2], [10, 12]]
    out = m.insert(intervals, [5, 6])
    for iv in out:
        iv[0] = -99  # the caller edits the result...
    assert intervals == [[1, 2], [10, 12]], "the output shares inner lists with the input: copy them"


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(400):
        intervals = random_disjoint(rng, rng.randint(0, 8))
        s = rng.randint(-2, 42)
        check(intervals, [s, s + rng.randint(0, 12)])
