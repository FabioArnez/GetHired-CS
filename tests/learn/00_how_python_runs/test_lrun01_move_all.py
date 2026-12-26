import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(src_items, dst_items):
    src, dst = list(src_items), list(dst_items)  # the caller's two lists
    m.move_all(src, dst)
    call = f"move_all(src, dst) with src = {src_items} and dst = {dst_items}"
    want = list(dst_items) + list(src_items)
    assert dst == want, f"{call}: afterwards the caller's dst is {dst}, expected {want}"
    assert src == [], f"{call}: afterwards the caller's src is {src}, expected [] (change the object, not the name)"


def test_examples():
    check([1, 2], [9])
    check([], [5])


def test_dst_keeps_its_old_items_first():
    check([3], [1, 2])
    check([7, 8, 9], [4, 5, 6])


def test_moving_into_an_empty_list():
    check([4, 5, 6], [])
    check([1], [])


def test_src_is_empty_afterwards():
    check([2, 2, 2], [2])
    check([0], [0, 0])


def test_nothing_to_move():
    # the loop never runs, but the function must still work
    check([], [])
    check([], [1, 2, 3])


def test_random_lists():
    rng = random.Random(11)
    for _ in range(300):
        src = [rng.randint(-5, 5) for _ in range(rng.randint(0, 6))]
        dst = [rng.randint(-5, 5) for _ in range(rng.randint(0, 6))]
        check(src, dst)
