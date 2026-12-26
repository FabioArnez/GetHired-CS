import random

from gymlib.loader import load_for

m = load_for(__file__)


def test_examples():
    assert m.k_smallest([5, 1, 4, 1, 3], 3) == [1, 1, 3]
    assert m.k_closest([(3, 4), (1, -1), (-1, 1), (0, 2)], 2) == [(-1, 1), (1, -1)]
    assert m.merge_sorted([[1, 4, 9], [2, 3], [], [0, 10]]) == [0, 1, 2, 3, 4, 9, 10]
    assert m.k_largest_stream(iter([5, 1, 9, 3, 7]), 2) == [9, 7]


def test_k_edge_cases():
    assert m.k_smallest([3, 1, 2], 0) == []
    assert m.k_smallest([3, 1, 2], 10) == [1, 2, 3], "k >= len(nums) returns everything, sorted"
    assert m.k_smallest([], 2) == []
    assert m.k_closest([(1, 1)], 5) == [(1, 1)]
    assert m.k_largest_stream(iter([4, 2]), 0) == []
    assert m.k_largest_stream(iter([4, 2]), 5) == [4, 2]
    assert m.k_largest_stream(iter([]), 3) == []


def test_k_closest_tie_break():
    pts = [(0, 3), (3, 0), (0, -3), (-3, 0), (2, 2)]
    got = m.k_closest(pts, 5)
    want = [(2, 2), (-3, 0), (0, -3), (0, 3), (3, 0)]
    assert got == want, f"got {got}, expected {want}: order by distance, then by (x, y)"


def test_merge_edge_cases():
    assert m.merge_sorted([]) == []
    assert m.merge_sorted([[], []]) == []
    assert m.merge_sorted([[2, 2, 2], [2, 2]]) == [2, 2, 2, 2, 2]
    assert m.merge_sorted([[-5, 0, 5]]) == [-5, 0, 5]


def test_stream_is_read_once_from_a_generator():
    def gen():
        yield from [8, 3, 10, 1, 7, 10, 2]

    assert m.k_largest_stream(gen(), 3) == [10, 10, 8]


def test_random_against_sorted():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randint(0, 25)
        nums = [rng.randint(-20, 20) for _ in range(n)]
        k = rng.randint(0, n + 2)
        got = m.k_smallest(nums, k)
        assert got == sorted(nums)[:k], f"k_smallest({nums}, {k}) = {got}"
        got = m.k_largest_stream((x for x in nums), k)
        assert got == sorted(nums, reverse=True)[:k], f"k_largest_stream({nums}, {k}) = {got}"
        pts = [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(n)]
        got = m.k_closest(pts, k)
        want = sorted(pts, key=lambda p: (p[0] ** 2 + p[1] ** 2, p))[:k]
        assert got == want, f"k_closest({pts}, {k}) = {got}, expected {want}"
        streams = [sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 5))]
        got = m.merge_sorted(streams)
        want = sorted(x for s in streams for x in s)
        assert got == want, f"merge_sorted({streams}) = {got}, expected {want}"
