import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)

KEYPAD = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}


def expected(digits):
    return sorted("".join(p) for p in itertools.product(*(KEYPAD[d] for d in digits)))


def check(digits):
    got = m.letter_combinations(digits)
    assert isinstance(got, list), f"letter_combinations({digits!r}) should return a list, got {type(got).__name__}"
    want = expected(digits)
    assert len(got) == len(set(got)), f"letter_combinations({digits!r}) contains duplicates"
    assert sorted(got) == want, f"letter_combinations({digits!r}) = {got}, expected (in any order) {want}"


def test_examples():
    check("46")
    assert sorted(m.letter_combinations("7")) == ["p", "q", "r", "s"]


def test_empty_input_gives_empty_list():
    assert m.letter_combinations("") == [], 'for "" return [] (no combinations), not [""]'


def test_four_letter_keys():
    check("79")
    check("9")


def test_repeated_digits():
    check("22")
    check("777")


def test_random_against_itertools():
    rng = random.Random(6)
    for _ in range(40):
        digits = "".join(rng.choice("23456789") for _ in range(rng.randint(1, 5)))
        check(digits)


def test_all_eight_digits():
    check("23456789")
