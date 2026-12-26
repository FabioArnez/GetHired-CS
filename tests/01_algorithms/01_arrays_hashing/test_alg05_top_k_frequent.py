import random
from collections import Counter

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, k):
    got = m.top_k_frequent(list(nums), k)
    counts = Counter(nums)
    ranked = sorted(counts.values(), reverse=True)
    assert ranked[k - 1] > (ranked[k] if k < len(ranked) else 0), "test bug: answer not unique"
    want = sorted(v for v in counts if counts[v] >= ranked[k - 1])
    assert isinstance(got, list), f"expected a list, got {type(got).__name__}"
    assert len(got) == k, f"top_k_frequent({nums}, {k}) returned {len(got)} values: {got}"
    assert sorted(got) == want, f"top_k_frequent({nums}, {k}) = {got}, expected {want} in any order"


def test_examples():
    check([4, 4, 4, 6, 6, 9], 2)
    check([7], 1)
    check([5, -1, 5, -1, 2, 5], 1)
    check([1, 1, 2, 2, 3], 2)


def test_all_values():
    check([3, 1, 2], 3)
    check([2, 2, 2, 2], 1)


def test_count_can_equal_n():
    check([8] * 50, 1)
    check([8] * 50 + [9], 2)


def test_random():
    rng = random.Random(1)
    for _ in range(200):
        nums = [rng.randint(-6, 6) for _ in range(rng.randint(1, 40))]
        ranked = sorted(Counter(nums).values(), reverse=True)
        # only the k for which the answer is unique (no tie across the cut)
        valid_k = [k for k in range(1, len(ranked) + 1) if k == len(ranked) or ranked[k - 1] > ranked[k]]
        check(nums, rng.choice(valid_k))


def test_large_input():
    rng = random.Random(3)
    k = 78 if langs.compiled() else 20  # compiled: about 10^5 numbers, so that counting with a list of pairs shows
    nums = []
    for v in range(50 * k):
        nums += [v] * (1 + v % 50)  # counts 1..50; values with count 50: 49, 99, ..., 50 * k - 1
    rng.shuffle(nums)
    got = m.top_k_frequent(nums, k)
    assert sorted(got) == list(range(49, 50 * k, 50)), f"got {sorted(got)}"
