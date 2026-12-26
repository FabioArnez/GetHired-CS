import copy
import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def as_table(items):
    """The nested list as a table of flat lists, which is what a C++ or Rust answer receives. An entry (True, k) stands
    for the list in row k, and row 0 is the outer list. A given function of the exercise puts the lists together."""
    table, waiting = [], [items]
    for lst in waiting:  # grows during the walk
        row = []
        for x in lst:
            if isinstance(x, list):
                row.append((True, len(waiting)))
                waiting.append(x)
            else:
                row.append((False, x))
        table.append(row)
    return table


def nesting_depth(items):
    return m.nesting_depth(as_table(items) if langs.compiled() else items)


def reference(items):
    """Depth of the nesting, without recursion: a stack of (list, its depth)."""
    best = 0
    stack = [(items, 1)]
    while stack:
        lst, depth = stack.pop()
        best = max(best, depth)
        for x in lst:
            if isinstance(x, list):
                stack.append((x, depth + 1))
    return best


def check(items):
    want = reference(items)
    got = nesting_depth(items)
    assert got == want, f"nesting_depth({items}) returned {got!r}, expected {want!r}"


def random_nested(rng, depth):
    out = []
    for _ in range(rng.randint(0, 4)):
        if depth > 0 and rng.random() < 0.4:
            out.append(random_nested(rng, depth - 1))
        else:
            out.append(rng.randint(0, 9))
    return out


def test_examples():
    check([4, 5, 6])
    check([])
    check([1, [2, 3], 4])
    check([1, [2, [3, []]], [5]])
    check([[[]], [[[7]]]])


def test_a_list_without_lists_has_depth_one():
    check([8])
    check([])
    check([3, 1, 2, 3, 1])


def test_empty_lists_count_as_lists():
    check([[]])
    check([[], [[]]])
    check([1, [], 2])


def test_the_deepest_list_decides():
    # the deepest list may come first, last or in the middle
    check([[[[1]]], [2], 3])
    check([3, [2], [[[1]]]])
    check([[1], [[[2]]], [3]])
    # depths are not added up: three lists of depth 1 inside give 2, not 4
    check([[1], [2], [3]])


def test_does_not_modify_the_input():
    items = [1, [2, [3, []]], [5]]
    before = copy.deepcopy(items)
    nesting_depth(items)
    assert items == before, f"nesting_depth changed its input from {before} to {items}"


def test_random_against_a_stack_of_lists():
    rng = random.Random(11)
    for _ in range(400):
        check(random_nested(rng, rng.randint(0, 5)))


def test_a_long_flat_list_needs_one_frame():
    n = 100_000
    got = nesting_depth(list(range(n)))
    assert got == 1, f"a flat list of {n} numbers has depth 1, got {got!r}"
    got = nesting_depth([[i] for i in range(n // 2)])
    assert got == 2, f"a list of {n // 2} lists of one number has depth 2, got {got!r}"


def test_two_hundred_levels():
    items: list = [0]
    for _ in range(199):
        items = [1, items, 2]
    got = nesting_depth(items)
    assert got == 200, f"200 lists inside each other have depth 200, got {got!r}"
