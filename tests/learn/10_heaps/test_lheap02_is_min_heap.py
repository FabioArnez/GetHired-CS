import heapq
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(h):
    """Cut the list into the levels of the tree. The j-th item of a level hangs under item j // 2 of the level above."""
    levels, start, width = [], 0, 1
    while start < len(h):
        levels.append(h[start : start + width])
        start += width
        width *= 2
    for above, below in zip(levels, levels[1:]):
        for j, value in enumerate(below):
            if value < above[j // 2]:
                return False
    return True


def check(h):
    before = list(h)
    got = m.is_min_heap(h)
    want = brute(before)
    assert got is want, f"is_min_heap({before}) returned {got!r}, expected {want!r}"
    assert h == before, f"is_min_heap({before}) changed the list to {h}: it must only read it"


def test_examples():
    check([2, 5, 3, 9, 6, 8, 4])
    check([1, 2, 3, 4])
    check([3, 5, 4, 2])
    check([7, 9, 6])


def test_equal_values_are_allowed():
    check([4, 4, 4])
    check([1, 1, 2, 1])
    check([2, 2, 1])


def test_empty_and_single():
    check([])
    check([5])
    check([5, 5])
    check([5, 4])


def test_a_heap_need_not_be_sorted():
    check([1, 9, 2])
    check([1, 9, 2, 10, 11, 3, 4])
    check([1, 5, 2, 8, 6, 3, 4, 9])


def test_smallest_in_front_is_not_enough():
    check([1, 5, 2, 6, 4, 3, 7])
    check([1, 2, 3, 4, 5, 6, 0])
    check([0, 3, 1, 2])


def test_the_last_parent_may_have_only_a_left_child():
    check([1, 3, 2, 4])  # index 3 is the only child of index 1
    check([1, 3, 2, 0])
    check([1, 3, 2, 5, 4, 6])
    check([1, 3, 2, 5, 4, 1])


def test_one_item_out_of_place_anywhere():
    rng = random.Random(6)
    for _ in range(150):
        h = [rng.randint(1, 30) for _ in range(rng.randint(2, 15))]
        heapq.heapify(h)
        check(h)
        i = rng.randrange(1, len(h))
        h[i] = h[(i - 1) // 2] - 1  # one below its parent
        check(h)


def test_random_lists():
    rng = random.Random(7)
    for _ in range(300):
        h = [rng.randint(0, 4) for _ in range(rng.randint(0, 7))]
        check(h)


def test_large_input_one_comparison_per_item():
    n = 400_000
    h = list(range(n))
    start = time.perf_counter()
    first = m.is_min_heap(h)
    h[-1] = -1
    second = m.is_min_heap(h)
    elapsed = time.perf_counter() - start
    assert first is True, f"a sorted list of {n} items is a heap: expected True, got {first!r}"
    assert second is False, f"with -1 in the last slot the list is no heap: expected False, got {second!r}"
    assert elapsed < 1.0, f"two checks of {n} items took {elapsed:.2f} s: one comparison per item is enough"
