import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(items, value):
    return [x for x in items if x != value] + [x for x in items if x == value]


def check(items, value):
    given = list(items)
    got = m.send_to_back(given, value)
    want = brute(items, value)
    assert got == want, f"send_to_back({items}, {value}) returned {got!r}, expected {want!r}"
    assert given == list(items), f"send_to_back({items}, {value}) changed its input to {given!r}: build a new list"


def test_examples():
    check([0, 4, 0, 7, 2], 0)
    check([5, 1, 5], 5)
    check([3, 1, 2], 9)
    check([], 0)


def test_value_does_not_occur():
    check([3, 1, 2], 0)
    check([7], 8)


def test_every_item_is_the_value():
    check([4, 4, 4], 4)
    check([0], 0)


def test_neighbouring_occurrences():
    # two equal values side by side: a loop that removes from the list it is walking skips the second one
    check([1, 2, 2, 3], 2)
    check([6, 6, 1, 6, 6], 6)


def test_other_values_keep_their_order():
    check([9, 0, 8, 0, 7, 0, 6], 0)
    check([2, -1, 2, -3, 5], 2)


def test_returns_a_new_list():
    items = [1, 0, 2]
    got = m.send_to_back(items, 0)
    assert got == [1, 2, 0], f"send_to_back([1, 0, 2], 0) returned {got!r}, expected [1, 2, 0]"
    assert got is not items, "send_to_back must return a new list, not the list it was given"
    assert items == [1, 0, 2], f"send_to_back changed its input to {items!r}: the input must stay [1, 0, 2]"


def test_random_against_two_filters():
    rng = random.Random(11)
    for _ in range(300):
        items = [rng.randint(-2, 3) for _ in range(rng.randint(0, 10))]
        check(items, rng.randint(-2, 3))


def test_large_input_in_one_pass():
    half = 250_000
    items = [0, 1] * half  # every second value moves to the back
    start = time.perf_counter()
    got = m.send_to_back(items, 0)
    elapsed = time.perf_counter() - start
    want = [1] * half + [0] * half
    assert got == want, f"wrong answer on [0, 1] repeated {half} times: expected {half} ones, then {half} zeros"
    assert elapsed < 1.0, (
        f"send_to_back took {elapsed:.2f} s on {2 * half} values, expected well under a second: "
        "is something being removed from, or inserted into, a list inside the loop?"
    )
