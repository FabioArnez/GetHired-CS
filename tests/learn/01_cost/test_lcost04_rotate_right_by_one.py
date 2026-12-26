import random
import re
import tracemalloc

from gymlib.loader import load_for

m = load_for(__file__)


def check(items):
    nums = list(items)
    want = nums[-1:] + nums[:-1]  # the reference: a rotated copy
    got = m.rotate_right_one(nums)
    if items and nums == list(items) and nums != want:
        raise AssertionError(
            f"after rotate_right_one({list(items)}) the list is unchanged, expected {want}. Giving the name "
            "`nums` to a new list inside the function does not change the caller's list: write into nums[i]"
        )
    assert nums == want, f"after rotate_right_one({list(items)}) the list is {nums}, expected {want}"
    assert got is None or got is nums, (
        f"rotate_right_one({list(items)}) returned {got!r}: change the list you were given and return None"
    )


def test_examples():
    check([1, 2, 3, 4])
    check([5, 6])


def test_empty_and_single_item():
    check([9])
    check([])


def test_first_value_is_not_smeared():
    # copying from left to right without care turns [1, 2, 3] into [1, 1, 1]
    check([1, 2, 3])
    check([1, 2, 3, 4, 5, 6, 7])


def test_repeated_values():
    check([4, 4, 1])
    check([0, 1, 0, 1])
    check([2, 2, 2, 3])


def test_n_rotations_give_the_original():
    start = [3, 1, 4, 1, 5, 9]
    nums = list(start)
    want = list(start)
    for k in range(1, len(start) + 1):
        m.rotate_right_one(nums)
        want = want[-1:] + want[:-1]
        assert nums == want, f"after {k} rotation(s) of {start} the list is {nums}, expected {want}"
    assert nums == start, f"{len(start)} rotations of {start} left {nums}, expected the list as it started"


def test_random_against_a_rotated_copy():
    rng = random.Random(5)
    for _ in range(300):
        check([rng.randint(-9, 9) for _ in range(rng.randint(0, 12))])


# A second container, or the library function that does the whole exercise, in the text of a C++ or Rust answer.
SECOND_LIST = re.compile(
    r"\b(?:vector|deque|list|stack|queue|make_unique|make_shared|malloc|Vec|VecDeque|Box)\b|\bvec!|\bnew\s+\w+\s*\["
    r"|=\s*\*?nums\s*[;,)]|\bauto\s+\w+\s*[({]\s*nums|\.\s*(?:clone|to_vec|to_owned|collect|concat)\b"
    r"|\brotate\w*\s*\("
)


def test_large_list_with_constant_extra_space():
    n = 50_000
    nums = list(range(n))
    want = [n - 1] + list(range(n - 1))
    answer = getattr(m, "_gym_answer", None)
    if answer is not None:  # C++ or Rust: tracemalloc only sees Python's memory, so search the text of the function
        m.rotate_right_one(nums)
        assert nums == want, f"a list of {n} items is not rotated: it starts with {nums[:3]} and ends with {nums[-3:]}"
        body = answer.body_of("rotate_right_one")
        found = [f"line {k}: {code.strip()}" for k, code in body if SECOND_LIST.search(code)]
        assert not found, (
            "in place means O(1) extra space: no second container of n items, and no rotate from the library. "
            "Found:\n  " + "\n  ".join(found)
        )
        return
    was_tracing = tracemalloc.is_tracing()
    tracemalloc.start()  # from here on, Python records every block of memory that is allocated
    try:
        tracemalloc.reset_peak()
        before = tracemalloc.get_traced_memory()[0]
        m.rotate_right_one(nums)
        extra = tracemalloc.get_traced_memory()[1] - before
    finally:
        if not was_tracing:
            tracemalloc.stop()
    assert nums == want, f"a list of {n} items is not rotated: it starts with {nums[:3]} and ends with {nums[-3:]}"
    limit = 20_000  # bytes; a second list or a slice of 50,000 items needs about 400,000
    assert extra < limit, (
        f"rotate_right_one allocated about {extra // 1000} kB while rotating {n} items, expected under "
        f"{limit // 1000} kB. In place means O(1) extra space: a slice or a second list of n items is O(n)"
    )
