import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(words):
    want = max(words, key=len, default="")
    got = m.longest_word(list(words))
    assert got == want, f"longest_word({words}) returned {got!r}, expected {want!r}"


def test_examples():
    check(["to", "learn", "is", "great"])
    check([])


def test_the_first_of_several():
    check(["ab", "cd", "ef"])


def test_the_last_word_is_the_longest():
    check(["a", "ab", "abc"])


def test_random():
    rng = random.Random(2)
    for _ in range(100):
        check(["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(1, 8))])
