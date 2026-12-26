import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    return sum(1 for j in range(len(nums)) for i in range(j) if nums[i] == nums[j])


def check(nums):
    got = m.equal_pairs(list(nums))
    want = brute(nums)
    assert got == want, f"equal_pairs({nums}) returned {got!r}, expected {want!r}"


def test_examples():
    check([5, 2, 5, 5])
    check([4, 4])
    check([1, 2, 3])
    check([7, 1, 7, 1, 1])


def test_no_pairs_at_all():
    check([8])
    check([3, 1, 2])
    check([])


def test_a_value_is_not_paired_with_itself():
    # one copy makes no pair, two copies make exactly one
    check([4])
    check([4, 9, 4])


def test_every_two_copies_form_a_pair():
    check([6, 6, 6])  # 3 pairs
    check([6, 6, 6, 6])  # 6 pairs
    check([0, 0, 0, 0, 0])  # 10 pairs


def test_negative_values_and_zero():
    check([-1, 0, -1, 0, 1])
    check([-5, -5, 5])


def test_random_against_all_pairs():
    rng = random.Random(11)
    for _ in range(300):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(1, 14))]
        check(nums)


def test_large_input_in_one_pass():
    n = 100_000
    got = m.equal_pairs([7] * n)
    want = n * (n - 1) // 2
    assert got == want, f"{n} equal values: expected {want} pairs, got {got!r}"
    got = m.equal_pairs(list(range(n)) + list(range(n)))
    assert got == n, f"the values 0..{n - 1}, each twice: expected {n} pairs, got {got!r}"
