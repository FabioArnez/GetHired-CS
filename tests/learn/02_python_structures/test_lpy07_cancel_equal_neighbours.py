import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(s):
    """Remove the leftmost pair of equal neighbours, again and again, until there is none."""
    letters = list(s)
    i = 0
    while i + 1 < len(letters):
        if letters[i] == letters[i + 1]:
            del letters[i : i + 2]
            i = 0
        else:
            i += 1
    return "".join(letters)


def check(s):
    got = m.cancel_pairs(s)
    want = brute(s)
    assert got == want, f"cancel_pairs({s!r}) returned {got!r}, expected {want!r}"


def test_examples():
    check("abba")
    check("abbaca")
    check("aaa")
    check("abc")


def test_nothing_to_cancel():
    check("a")
    check("abab")
    check("")  # the empty string, together with inputs that reach the missing lines


def test_everything_cancels():
    check("aa")
    check("abccba")
    check("aabbcc")


def test_new_neighbours_cancel_too():
    # removing "cc" brings the two b's together, and then the two a's
    check("xabccbay")
    check("abcddcbaz")


def test_odd_runs_leave_one():
    check("aaa")
    check("aaaaa")
    check("baaab")


def test_random_against_repeated_removal():
    rng = random.Random(4)
    for _ in range(400):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 14)))
        check(s)


def test_large_input_with_a_deep_stack():
    half = "ab" * 100_000
    s = half + half[::-1]  # 400 000 letters: the stack grows to 200 000, then everything cancels
    start = time.perf_counter()
    got = m.cancel_pairs(s)
    elapsed = time.perf_counter() - start
    assert got == "", f"a string followed by its mirror image cancels completely: expected '', got {len(got)} letters"
    assert elapsed < 1.0, (
        f"cancel_pairs took {elapsed:.2f} s on {len(s)} letters, expected well under a second: "
        "peek, pop and push must all work at the right end of the list ([-1], pop(), append)"
    )
    got = m.cancel_pairs(half + "c")
    assert got == half + "c", f"no two neighbours are equal, so nothing cancels: expected all {len(half) + 1} letters, got {len(got)}"
