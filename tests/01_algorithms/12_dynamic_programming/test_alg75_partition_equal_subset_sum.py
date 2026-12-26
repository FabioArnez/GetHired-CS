import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """Try every subset (small inputs only)."""
    total = sum(nums)
    return any(
        2 * sum(c) == total for r in range(len(nums) + 1) for c in itertools.combinations(nums, r)
    )


def bitset(nums):
    """Reachable subset sums as the bits of one big integer (independent fast reference)."""
    bits = 1
    for x in nums:
        bits |= bits << x
    total = sum(nums)
    return total % 2 == 0 and (bits >> (total // 2)) & 1 == 1


def check(nums, want):
    original = list(nums)
    got = m.can_partition(nums)
    assert got == want, f"can_partition({original}) = {got}, expected {want}"
    assert nums == original, "can_partition must not modify its input"


def test_examples():
    check([3, 1, 4, 2, 2], True)
    check([2, 3, 7], False)
    check([1, 3], False)
    check([5, 5], True)


def test_each_element_used_once():
    # An upward inner loop would reuse one element: 2 + 2 = 4 = 8 / 2, or 1 + 1 = 2.
    check([2, 6], False)
    check([1, 3], False)
    check([1, 1, 4], False)


def test_small_cases():
    check([1], False)
    check([2], False)
    check([1, 1], True)
    check([1, 2, 3], True)
    check([100, 100, 100, 100], True)


def test_random_against_brute_force():
    rng = random.Random(22)
    for _ in range(250):
        nums = [rng.randint(1, 12) for _ in range(rng.randint(1, 11))]
        check(nums, brute(nums))


def test_hard_false_even_total():
    # Total 298 is even, but every element is even and 149 is odd: impossible. Backtracking over
    # subsets explores an astronomical number of them before giving up.
    check([2] * 99 + [100], False)
    check([4] * 60 + [6] * 30 + [2], False)


def test_large_random_against_bitset():
    rng = random.Random(23)
    for _ in range(10):
        nums = [rng.randint(1, 100) for _ in range(rng.randint(100, 200))]
        check(nums, bitset(nums))
    for _ in range(5):  # sparse odd values: many False answers
        nums = [rng.choice([3, 9, 27, 81, 97]) * 2 - 1 for _ in range(150)]
        check(nums, bitset(nums))
