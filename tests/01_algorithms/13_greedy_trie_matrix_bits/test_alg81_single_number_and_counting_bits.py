import random
from collections import Counter

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def check_single(nums):
    original = list(nums)
    want = next(x for x, k in Counter(original).items() if k == 1)
    got = m.single_number(nums)
    shown = original if len(original) <= 20 else f"<list of {len(original)}>"
    assert got == want, f"single_number({shown}) = {got}, expected {want}"
    assert nums == original, "single_number must not modify its input"


def make_case(rng, pairs, lo=-30_000, hi=30_000):
    values = rng.sample(range(lo, hi + 1), pairs + 1)
    single, doubled = values[0], values[1:]
    nums = doubled + doubled + [single]
    rng.shuffle(nums)
    return nums


def test_single_number_examples():
    assert m.single_number([6, 2, 9, 2, 6]) == 9
    assert m.single_number([-7, 3, 3]) == -7
    assert m.single_number([9]) == 9


def test_single_number_zero_and_negatives():
    check_single([0, 5, 5])
    check_single([5, 0, 5])  # the single value can be 0
    check_single([-1, -1, -2])
    check_single([-3, 7, -3, 7, 0])


def test_single_number_random():
    rng = random.Random(31)
    for _ in range(100):
        check_single(make_case(rng, rng.randint(0, 20)))


def test_single_number_large():
    # A compiled O(n^2) answer needs well below 0.1 s for one list, so it gets several.
    for seed in range(32, 37) if langs.compiled() else [32]:
        check_single(make_case(random.Random(seed), 14_999))


def test_count_bits_examples():
    assert m.count_bits(6) == [0, 1, 1, 2, 1, 2, 2]
    assert m.count_bits(0) == [0]
    assert m.count_bits(1) == [0, 1]


def test_count_bits_against_bin():
    for n in [2, 3, 7, 8, 16, 31, 100, 1023, 1024]:
        got = m.count_bits(n)
        want = [bin(i).count("1") for i in range(n + 1)]
        assert len(got) == n + 1, f"count_bits({n}) should have length {n + 1}, got {len(got)}"
        bad = [i for i in range(n + 1) if got[i] != want[i]]
        assert not bad, f"count_bits({n})[{bad[0]}] = {got[bad[0]]}, expected {want[bad[0]]}"


def test_count_bits_large():
    n = 100_000
    got = m.count_bits(n)
    assert len(got) == n + 1
    assert got == [i.bit_count() for i in range(n + 1)], "count_bits(100000) has wrong entries"
