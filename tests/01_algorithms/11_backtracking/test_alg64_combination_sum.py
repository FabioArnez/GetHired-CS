import itertools
import random
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


def brute(candidates, target):
    """Every multiset of candidates (combinations_with_replacement) that sums to target."""
    out = set()
    for r in range(1, target // min(candidates) + 1):
        for combo in itertools.combinations_with_replacement(sorted(candidates), r):
            if sum(combo) == target:
                out.add(combo)
    return sorted(out)


def check(candidates, target):
    original = list(candidates)
    got = m.combination_sum(candidates, target)
    assert isinstance(got, list), f"combination_sum should return a list, got {type(got).__name__}"
    norm = sorted(tuple(sorted(c)) for c in got)
    dupes = sorted(c for c, k in Counter(norm).items() if k > 1)
    assert not dupes, (
        f"combination_sum({original}, {target}) repeats combinations {[list(d) for d in dupes]}: "
        "the same numbers in a different order count as the same combination"
    )
    want = brute(original, target)
    assert norm == want, (
        f"combination_sum({original}, {target}) = {got}, expected (in any order) {[list(c) for c in want]}"
    )
    assert candidates == original, f"combination_sum must not modify its input: {original} became {candidates}"


def test_examples():
    check([3, 4, 5, 7], 10)
    check([2, 5], 9)
    assert m.combination_sum([4, 6], 5) == []


def test_reuse_is_allowed():
    # [2, 2, 2] needs the same candidate three times.
    check([2], 6)
    check([3, 2], 6)


def test_single_candidate_equal_to_target():
    check([7], 7)
    check([1], 1)


def test_unsorted_input_is_left_untouched():
    check([7, 3, 2, 6], 7)


def test_random_against_brute_force():
    rng = random.Random(3)
    for _ in range(80):
        k = rng.randint(1, 5)
        candidates = rng.sample(range(2, 13), k)
        target = rng.randint(1, 22)
        check(candidates, target)


def count_multisets(candidates, target):
    """Number of multisets summing to target (DP, candidates in the outer loop)."""
    ways = [1] + [0] * target
    for c in candidates:
        for a in range(c, target + 1):
            ways[a] += ways[a - c]
    return ways[target]


def test_many_combinations():
    # Candidates 1..12 and target 24: 1380 answers. Checked by validity + an independent count.
    candidates, target = list(range(12, 0, -1)), 24
    got = m.combination_sum(candidates, target)
    norm = [tuple(sorted(c)) for c in got]
    bad = [list(c) for c in norm if sum(c) != target or not set(c) <= set(candidates)]
    assert not bad, f"these combinations do not sum to {target} using the candidates: {bad[:3]}"
    assert len(set(norm)) == len(norm), "some combinations are repeated (as multisets)"
    want = count_multisets(candidates, target)
    assert len(norm) == want, f"combination_sum(1..12, 24) returned {len(norm)} combinations, expected {want}"
