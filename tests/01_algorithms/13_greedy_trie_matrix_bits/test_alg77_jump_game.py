import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """O(n^2)-ish DP: mark every index reachable from each reachable index."""
    n = len(nums)
    ok = [False] * n
    ok[0] = True
    for i in range(n):
        if ok[i]:
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                ok[j] = True
    return ok[-1]


def check(nums, want=None):
    original = list(nums)
    if want is None:
        want = brute(original)
    got = m.can_jump(nums)
    shown = original if len(original) <= 30 else f"<list of {len(original)}>"
    assert got == want, f"can_jump({shown}) = {got}, expected {want}"
    assert nums == original, "can_jump must not modify its input"


def test_examples():
    check([1, 3, 0, 0, 2], True)
    check([2, 1, 0, 3], False)
    check([0], True)
    check([1, 0, 1], False)


def test_jumping_over_zeros():
    check([2, 0, 0], True)
    check([3, 0, 0, 0], True)
    check([2, 0, 0, 1], False)
    check([1, 2, 0, 0, 5], False)
    check([0, 1], False)


def test_random_against_brute_force():
    rng = random.Random(26)
    for _ in range(500):
        n = rng.randint(1, 20)
        nums = [rng.choice([0, 0, 1, 1, 2, 3]) for _ in range(n)]
        check(nums)


def test_large_inputs_are_linear_time():
    n = 100_000
    check([n] * n, True)
    check([1] * n, True)
    # Reach stops 100 short of the end: the marking DP does ~5 * 10^7 steps before failing.
    check([500] * (n - 600) + [0] * 600, False)
    check([1] * (n - 2) + [0, 0], False)
