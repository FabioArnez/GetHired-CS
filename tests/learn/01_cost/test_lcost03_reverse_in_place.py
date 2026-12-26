import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(items):
    nums = list(items)
    want = nums[::-1]  # the reference: a reversed copy
    got = m.reverse_in_place(nums)
    assert nums == want, f"after reverse_in_place({list(items)}) the list is {nums}, expected {want}"
    assert got is None or got is nums, (
        f"reverse_in_place({list(items)}) returned {got!r}: change the list you were given and return None"
    )


def test_examples():
    check([1, 2, 3, 4])
    check([7, 8, 9])


def test_short_lists():
    # lists of length 0 and 1 have nothing to swap; length 2 and 3 are the first that do
    check([])
    check([5])
    check([1, 2])
    check([1, 2, 3])


def test_odd_and_even_lengths():
    for n in range(2, 12):
        check(range(n))


def test_repeated_values():
    check([4, 4, 1])
    check([0, 1, 0, 1])
    check([2, 2, 2, 3])


def test_reversing_twice_gives_the_original():
    start = [3, 1, 4, 1, 5, 9, 2, 6]
    nums = list(start)
    m.reverse_in_place(nums)
    assert nums == start[::-1], f"after reverse_in_place({start}) the list is {nums}, expected {start[::-1]}"
    m.reverse_in_place(nums)
    assert nums == start, f"two reversals of {start} left {nums}, expected the list as it started"


def test_random_against_a_reversed_copy():
    rng = random.Random(4)
    for _ in range(300):
        check([rng.randint(-9, 9) for _ in range(rng.randint(0, 12))])


def test_large_list():
    n = 200_000
    nums = list(range(n))
    m.reverse_in_place(nums)
    assert nums[0] == n - 1 and nums[-1] == 0 and nums[n // 2] == n - 1 - n // 2, (
        f"a list of {n} items is not reversed: it starts with {nums[:3]} and ends with {nums[-3:]}"
    )
    assert nums == list(range(n - 1, -1, -1)), f"a list of {n} items is not fully reversed"
