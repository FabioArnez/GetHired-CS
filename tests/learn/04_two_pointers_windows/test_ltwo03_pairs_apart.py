import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, d):
    values = set(nums)
    return [[x, x + d] for x in sorted(values) if x + d in values]


def check(nums, d):
    given = list(nums)
    got = m.pairs_apart(given, d)
    want = brute(nums, d)
    assert isinstance(got, list), f"pairs_apart({nums}, {d}) returned {got!r}, expected a list of pairs"
    as_lists = [list(p) for p in got]
    assert as_lists == want, f"pairs_apart({nums}, {d}) returned {got!r}, expected {want!r}"
    assert given == list(nums), f"pairs_apart({nums}, {d}) changed its input to {given}"


def test_examples():
    check([1, 3, 4, 6, 9], 3)
    check([2, 2, 5, 5, 5, 8], 3)
    check([-4, -1, 0, 3], 4)
    check([1, 2, 4, 8], 5)


def test_each_pair_of_values_once():
    check([1, 1, 1, 2, 2, 2], 1)
    check([4, 4, 7, 7], 3)
    check([0, 0, 5, 5, 5, 10, 10], 5)
    check([3, 3, 3, 3], 2)


def test_copies_on_one_side_only():
    check([1, 4, 4, 4], 3)
    check([1, 1, 1, 4], 3)
    check([1, 1, 2, 4, 4, 5], 3)


def test_chains_share_a_value():
    # 2, 4, 6, 8: every inner value is the larger one of one pair and the smaller one of the next
    check([2, 4, 6, 8], 2)
    check([1, 2, 3, 4, 5], 1)
    check([1, 2, 3, 4, 5], 2)


def test_no_pair():
    check([1, 2, 3], 7)
    check([10, 20, 30], 5)
    check([5, 5, 5], 1)


def test_negative_values():
    check([-9, -6, -3, 0, 3], 6)
    check([-5, -5, -1, -1], 4)


def test_short_lists():
    # the lists of length 0 and 1 never enter the loop, so they share a test with lists that do
    check([], 2)
    check([7], 2)
    check([7, 9], 2)
    check([7, 9], 1)


def test_random_against_a_set():
    rng = random.Random(21)
    for _ in range(500):
        nums = sorted(rng.randint(-6, 12) for _ in range(rng.randint(2, 10)))
        check(nums, rng.randint(1, 6))


def test_large_input_with_many_copies():
    n = 100_000
    nums = sorted([k % 50 for k in range(n)])  # the values 0..49, 2000 copies of each
    got = m.pairs_apart(nums, 7)
    want = [[x, x + 7] for x in range(43)]
    assert [list(p) for p in got] == want, (
        f"{n} values (0..49, 2000 copies of each) with d = 7: expected the {len(want)} pairs "
        f"[0, 7] ... [42, 49], got {len(got)} pair(s) starting with {got[:3]!r}"
    )
