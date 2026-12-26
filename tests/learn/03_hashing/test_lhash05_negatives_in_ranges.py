import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, questions):
    return [sum(1 for p in range(lo, hi + 1) if nums[p] < 0) for lo, hi in questions]


def check(nums, questions):
    got = m.negatives_in_ranges(list(nums), list(questions))
    want = brute(nums, questions)
    assert got == want, f"negatives_in_ranges({nums}, {questions}) returned {got!r}, expected {want!r}"


def test_examples():
    nums = [4, -1, -7, 0, -2]
    check(nums, [(0, 4), (1, 2), (3, 3), (4, 4)])
    check(nums, [(0, 0), (2, 3)])
    check(nums, [])


def test_both_ends_are_included():
    nums = [-3, 5, -8, -1]
    check(nums, [(2, 3)])  # the last position counts
    check(nums, [(0, 0)])  # one position, and it is negative
    check(nums, [(0, 2), (1, 3)])


def test_questions_that_start_at_position_zero():
    check([-1, -1, 2, -1], [(0, 1), (0, 2), (0, 3)])


def test_zero_is_not_negative():
    check([0, 0, -4, 0], [(0, 1), (0, 3), (3, 3)])


def test_it_counts_values_and_does_not_add_them():
    check([-10, -20, 30], [(0, 2), (0, 1), (2, 2)])


def test_every_range_of_a_short_list():
    nums = [2, -6, -6, 1, -9, 3]
    check(nums, [(lo, hi) for lo in range(len(nums)) for hi in range(lo, len(nums))])
    # no values means no questions; the answer list is empty
    assert m.negatives_in_ranges([], []) == [], "negatives_in_ranges([], []) should return []"


def test_random_against_direct_counting():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 10)
        nums = [rng.randint(-4, 4) for _ in range(n)]
        questions = []
        for _ in range(rng.randint(0, 6)):
            lo = rng.randrange(n)
            questions.append((lo, rng.randint(lo, n - 1)))
        check(nums, questions)


def test_large_input_one_table_many_questions():
    n = 100_000
    nums = [-1 if p % 2 == 0 else 1 for p in range(n)]  # the negatives sit at the even positions
    questions = [(q, n - 1 - q) for q in range(n // 2)]  # long, overlapping ranges
    got = m.negatives_in_ranges(nums, questions)
    # even positions in lo..hi: those up to hi, minus those below lo
    want = [(hi // 2 + 1) - ((lo + 1) // 2) for lo, hi in questions]
    assert got == want, (
        f"wrong answers on a list of {n} values with {len(questions)} questions; "
        f"the first three should be {want[:3]}, got {got[:3] if isinstance(got, list) else got!r}"
    )
