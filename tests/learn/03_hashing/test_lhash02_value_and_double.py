import random

from gymlib.loader import load_for

m = load_for(__file__)


def exists(nums):
    return any(
        nums[i] == 2 * nums[j] or nums[j] == 2 * nums[i]
        for j in range(len(nums))
        for i in range(j)
    )


def check(nums):
    got = m.value_and_double(list(nums))
    if not exists(nums):
        assert got is None, f"value_and_double({nums}) returned {got!r}, but no value is twice another: expected None"
        return
    assert isinstance(got, list) and len(got) == 2, f"value_and_double({nums}) returned {got!r}, expected a list [i, j]"
    i, j = got
    assert 0 <= i < j < len(nums), f"value_and_double({nums}) returned {got}: positions must satisfy 0 <= i < j < {len(nums)}"
    a, b = nums[i], nums[j]
    assert a == 2 * b or b == 2 * a, f"value_and_double({nums}) returned {got}: {a} and {b} are not a value and its double"


def test_examples():
    check([7, 3, 10, 6])
    check([8, 1, 4])
    check([3, 1, 7, 11])


def test_double_before_or_after():
    check([5, 10])
    check([10, 5])


def test_zeros():
    check([0, 5, 0])
    check([0, 5])
    check([0])


def test_odd_values_have_no_half():
    # 7 // 2 == 3, but 3 is not half of 7
    check([3, 7])
    check([7, 3])
    check([1, 3, 5, 9])


def test_negative_values():
    check([-4, 1, -2])
    check([-3, -7])
    check([-1, 5, -2])


def test_empty_and_single():
    check([])
    check([4])


def test_random_against_all_pairs():
    rng = random.Random(7)
    for _ in range(400):
        nums = [rng.randint(-12, 12) for _ in range(rng.randint(0, 8))]
        check(nums)


def test_large_input_in_one_pass():
    n = 50_000
    nums = [2 * k + 1 for k in range(n)]  # odd values only: no value is twice another
    assert m.value_and_double(nums) is None, "a list of odd values has no value-and-double pair: expected None"
    nums.append(2)  # 2 is twice the 1 at position 0
    assert m.value_and_double(nums) == [0, n], f"expected [0, {n}] once 2 is appended to the odd values"
