import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums):
    original = list(nums)
    got = m.permutations(nums)
    assert isinstance(got, list), f"permutations({original}) should return a list, got {type(got).__name__}"
    assert all(isinstance(p, list) for p in got), f"permutations({original}): each permutation should be a list"
    norm = sorted(tuple(p) for p in got)
    assert len(norm) == len(set(norm)), f"permutations({original}) contains duplicates: {got}"
    want = sorted(itertools.permutations(original))
    assert norm == want, f"permutations({original}) = {got}, expected (in any order) {[list(p) for p in want]}"
    assert nums == original, f"permutations must not modify its input: {original} became {nums}"


def test_examples():
    check([1, 2, 3])
    check([0, 1])
    assert m.permutations([7]) == [[7]]


def test_empty_list_has_one_permutation():
    assert m.permutations([]) == [[]], "the empty list has exactly one ordering, the empty one -> [[]]"


def test_negative_values():
    check([-1, 0, 1])
    check([5, -5, 10, -10])


def test_random_against_itertools():
    rng = random.Random(2)
    for _ in range(30):
        n = rng.randint(1, 6)
        check(rng.sample(range(-30, 31), n))


def test_eight_elements():
    got = m.permutations(list(range(8)))
    assert len(got) == 40320, f"8 distinct values have 8! = 40320 permutations, got {len(got)}"
    assert len(set(map(tuple, got))) == 40320, "some permutations are repeated"
    assert all(sorted(p) == list(range(8)) for p in got), "every permutation must use each value exactly once"
