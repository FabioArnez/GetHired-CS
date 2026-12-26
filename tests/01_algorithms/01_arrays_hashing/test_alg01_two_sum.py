import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, target):
    got = m.two_sum(list(nums), target)
    assert isinstance(got, list) and len(got) == 2, f"expected a list [i, j], got {got!r}"
    i, j = got
    assert i < j, f"indices must satisfy i < j, got {got}"
    assert nums[i] + nums[j] == target, f"nums[{i}] + nums[{j}] = {nums[i] + nums[j]}, expected {target}"


def test_examples():
    assert m.two_sum([2, 7, 11, 15], 9) == [0, 1]
    assert m.two_sum([3, 2, 4], 6) == [1, 2]
    assert m.two_sum([3, 3], 6) == [0, 1]


def test_negative_and_zero():
    check([-3, 4, 3, 90], 0)
    check([0, 4, 3, 0], 0)
    check([-1, -2, -3, -4, -5], -8)


def test_does_not_reuse_an_element():
    # 3 + 3 == 6 would be wrong: there is only one 3.
    assert m.two_sum([3, 2, 4], 6) == [1, 2]


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randint(2, 30)
        nums = [rng.randint(-50, 50) for _ in range(n)]
        i, j = sorted(rng.sample(range(n), 2))
        target = nums[i] + nums[j]
        check(nums, target)


def test_large_input_is_linear_time():
    n = 100_000
    nums = list(range(n))
    assert m.two_sum(nums, (n - 1) + (n - 2)) == [n - 2, n - 1]
