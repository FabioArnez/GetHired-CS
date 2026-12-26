import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def expected(nums):
    """All subsets via itertools, normalised (each subset sorted, list sorted)."""
    return sorted(tuple(sorted(c)) for r in range(len(nums) + 1) for c in itertools.combinations(nums, r))


def check(nums):
    original = list(nums)
    got = m.subsets(nums)
    assert isinstance(got, list), f"subsets({original}) should return a list, got {type(got).__name__}"
    assert all(isinstance(s, list) for s in got), f"subsets({original}): every subset should be a list"
    norm = sorted(tuple(sorted(s)) for s in got)
    dupes = [s for s, k in itertools.groupby(norm) if len(list(k)) > 1]
    assert not dupes, (
        f"subsets({original}) contains duplicates, e.g. {list(dupes[0])} "
        "(did you append `path` itself instead of a copy?)"
    )
    want = expected(original)
    assert norm == want, f"subsets({original}) = {got}, expected (in any order) {[list(s) for s in want]}"
    assert nums == original, f"subsets must not modify its input: {original} became {nums}"


def test_examples():
    check([1, 2, 3])
    check([0])
    assert m.subsets([]) == [[]], "the empty list has exactly one subset: the empty one -> [[]]"


def test_negative_values():
    check([-1, 5])
    check([-3, 0, 3, 7])


def test_random_against_itertools():
    rng = random.Random(1)
    for _ in range(60):
        n = rng.randint(0, 8)
        check(rng.sample(range(-20, 21), n))


def test_output_size_is_two_to_the_n():
    nums = list(range(12))
    got = m.subsets(nums)
    assert len(got) == 2**12, f"12 distinct values have 2^12 = 4096 subsets, got {len(got)}"
    assert len({tuple(sorted(s)) for s in got}) == 2**12, "some subsets are repeated"
