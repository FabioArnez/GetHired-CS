import random
from itertools import combinations

from gymlib.loader import load_for

m = load_for(__file__)


def kept_words(word):
    """Every word that can be made from `word` by deleting letters (the empty word included)."""
    out = set()
    for size in range(len(word) + 1):
        for places in combinations(range(len(word)), size):
            out.add("".join(word[p] for p in places))
    return out


def brute(a, b, cost_a, cost_b):
    """Try every word that both can be cut down to; pay for the letters that go."""
    common = kept_words(a) & kept_words(b)
    return min((len(a) - len(w)) * cost_a + (len(b) - len(w)) * cost_b for w in common)


def check(a, b, cost_a, cost_b):
    got = m.cheapest_to_equal(a, b, cost_a, cost_b)
    want = brute(a, b, cost_a, cost_b)
    assert got == want, f"cheapest_to_equal({a!r}, {b!r}, {cost_a}, {cost_b}) returned {got!r}, expected {want!r}"


def test_examples():
    assert m.cheapest_to_equal("cart", "chat", 1, 1) == 2, 'cheapest_to_equal("cart", "chat", 1, 1) should be 2'
    assert m.cheapest_to_equal("cart", "chat", 5, 2) == 7, 'cheapest_to_equal("cart", "chat", 5, 2) should be 7'
    assert m.cheapest_to_equal("ab", "ba", 3, 1) == 4, 'cheapest_to_equal("ab", "ba", 3, 1) should be 4'
    assert m.cheapest_to_equal("same", "same", 6, 6) == 0, 'cheapest_to_equal("same", "same", 6, 6) should be 0'


def test_one_word_is_empty():
    assert m.cheapest_to_equal("abc", "", 4, 9) == 12, 'cheapest_to_equal("abc", "", 4, 9) should be 12: three letters of a'
    assert m.cheapest_to_equal("", "abc", 4, 9) == 27, 'cheapest_to_equal("", "abc", 4, 9) should be 27: three letters of b'
    assert m.cheapest_to_equal("", "", 4, 9) == 0, 'cheapest_to_equal("", "", 4, 9) should be 0'


def test_the_two_prices_are_not_swapped():
    # only letters of the longer word have to go, so only its price is paid
    check("abcd", "bd", 7, 1)
    check("bd", "abcd", 7, 1)
    check("xay", "a", 2, 50)
    check("a", "xay", 2, 50)


def test_nothing_in_common():
    check("abc", "xy", 3, 5)
    check("q", "z", 10, 1)


def test_equal_prices_count_the_deletions():
    check("stone", "tones", 1, 1)
    check("tea", "seat", 1, 1)
    check("banana", "bandana", 1, 1)


def test_random_against_trying_every_common_word():
    rng = random.Random(14)
    for _ in range(300):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
        check(a, b, rng.randint(1, 9), rng.randint(1, 9))


def test_long_words_need_the_table():
    # 300 letters each: trying every way to delete would never finish
    a = "ab" * 150
    b = "ba" * 150
    got = m.cheapest_to_equal(a, b, 3, 2)
    assert got == 5, f"'ab' * 150 against 'ba' * 150 with prices 3 and 2: expected 5 (one letter from each word), got {got!r}"
