import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(words):
    want = {n: [w for w in words if len(w) == n] for n in {len(w) for w in words}}
    got = m.group_by_length(list(words))
    assert got == want, f"group_by_length({words}) returned {got!r}, expected {want}"


def test_examples():
    check(["to", "be", "or", "not"])


def test_the_order_of_the_words_is_kept():
    check(["b", "a", "c", "a"])


def test_an_empty_word_has_length_0():
    check(["", "x", ""])


def test_random():
    rng = random.Random(5)
    for _ in range(100):
        check(["".join(rng.choice("ab") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(1, 8))])
