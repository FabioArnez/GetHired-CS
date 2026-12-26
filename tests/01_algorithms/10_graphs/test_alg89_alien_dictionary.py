import itertools
import random
import string

from gymlib.loader import load_for

m = load_for(__file__)

ALPHA = string.ascii_lowercase


def letters_of(words):
    return set("".join(words))


def first_unsorted_pair(words, order):
    """Translate each word into ranks under `order` ('a' = first letter of `order`, ...) and
    return the first adjacent pair that is out of order, or None if `words` is sorted."""
    table = str.maketrans(order, ALPHA[: len(order)])
    keys = [w.translate(table) for w in words]
    for i in range(len(words) - 1):
        if keys[i] > keys[i + 1]:
            return words[i], words[i + 1]
    return None


def brute_possible(words):
    """Reference: try every ordering of the letters that appear (at most 6! = 720 here)."""
    letters = sorted(letters_of(words))
    return any(first_unsorted_pair(words, "".join(p)) is None for p in itertools.permutations(letters))


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "..."


def check(words, possible=None):
    if possible is None:
        possible = brute_possible(words)
    got = m.alien_order(list(words))
    assert isinstance(got, str), f"alien_order({short(words)}) should return a str, got {got!r}"
    if not possible:
        assert got == "", f"alien_order({short(words)}) = {got!r}, expected '' (no letter order sorts these words)"
        return
    letters = "".join(sorted(letters_of(words)))
    assert got != "", f"alien_order({short(words)}) = '', but a valid order exists (letters: {letters!r})"
    assert len(got) == len(set(got)) and set(got) == set(letters), (
        f"alien_order({short(words)}) = {got!r}: expected each of the letters {letters!r} exactly once"
    )
    bad = first_unsorted_pair(words, got)
    assert bad is None, (
        f"alien_order({short(words)}) = {got!r}, but under that order {bad[0]!r} should come after {bad[1]!r}"
    )


def sort_under(words, hidden):
    table = str.maketrans(hidden, ALPHA[: len(hidden)])
    return sorted(words, key=lambda w: w.translate(table))


def random_words(rng, letters, count, max_len=4):
    return ["".join(rng.choice(letters) for _ in range(rng.randint(1, max_len))) for _ in range(count)]


def test_examples():
    got = m.alien_order(["zx", "zy", "xy", "yz"])
    assert got == "zxy", f"alien_order(['zx', 'zy', 'xy', 'yz']) = {got!r}, expected 'zxy' (the only valid order)"
    got = m.alien_order(["ca", "cb", "ba"])
    assert got in ("acb", "cab"), f"alien_order(['ca', 'cb', 'ba']) = {got!r}, expected 'acb' or 'cab'"
    check(["ab", "ac"], True)
    check(["x", "y", "x"], False)
    check(["abc", "ab"], False)
    got = m.alien_order(["q"])
    assert got == "q", f"alien_order(['q']) = {got!r}, expected 'q'"


def test_one_word_gives_no_constraints():
    check(["banana"], True)  # any order of b, a, n
    check(["z"], True)


def test_all_words_equal_and_duplicate_neighbours():
    got = m.alien_order(["aa", "aa", "aa"])
    assert got == "a", f"alien_order(['aa', 'aa', 'aa']) = {got!r}, expected 'a'"
    check(["cab", "cab"], True)
    check(["ab", "ab", "ac", "ac", "b", "b"], True)


def test_single_letter_words_fix_the_order():
    for words in (["b", "a", "c"], ["e", "d", "c", "b", "a"], ["m", "k", "m"]):
        want = "".join(dict.fromkeys(words)) if len(set(words)) == len(words) else ""
        got = m.alien_order(list(words))
        assert got == want, f"alien_order({words}) = {got!r}, expected {want!r}"


def test_prefix_trap():
    check(["abc", "ab"], False)  # a word can never come after its own proper prefix
    check(["xxx", "xx"], False)
    check(["ca", "cb", "ba", "b"], False)  # consistent letters, but "b" after "ba"
    check(["ab", "abc"], True)  # prefix first is fine
    got = m.alien_order(["x", "xx", "xxx"])
    assert got == "x", f"alien_order(['x', 'xx', 'xxx']) = {got!r}, expected 'x'"


def test_only_the_first_difference_counts():
    # "ab" < "ba" says a < b. The second letters (b vs a) say NOTHING: adding b < a too would
    # invent a cycle.
    got = m.alien_order(["ab", "ba"])
    assert got == "ab", f"alien_order(['ab', 'ba']) = {got!r}, expected 'ab'"
    got = m.alien_order(["abc", "bca", "cab"])
    assert got == "abc", f"alien_order(['abc', 'bca', 'cab']) = {got!r}, expected 'abc'"


def test_repeated_constraint_is_not_a_cycle():
    # b < c is implied twice (ab/ac and bb/bc); a < b once. The only answer is "abc".
    got = m.alien_order(["ab", "ac", "bb", "bc"])
    assert got == "abc", f"alien_order(['ab', 'ac', 'bb', 'bc']) = {got!r}, expected 'abc'"


def test_cycles():
    check(["a", "b", "c", "a"], False)
    check(["ab", "ac", "bc", "ba"], False)  # b < c, a < b, c < a
    check(["za", "zb", "ca", "cb", "ab", "az"], False)  # a < b, z < c, c < a, then b < z closes z-c-a-b-z


def test_letters_without_constraints_are_included():
    check(["xyz", "xyw"], True)  # only z < w is known; x and y must still appear
    check(["ab", "cd", "ce"], True)


def test_random_sorted_lists_are_always_valid():
    rng = random.Random(1)
    for _ in range(300):
        hidden = "".join(rng.sample(ALPHA, rng.randint(1, 6)))  # a hidden order of a few letters
        words = sort_under(random_words(rng, hidden, rng.randint(1, 8)), hidden)
        check(words, True)


def test_random_lists_against_brute_force():
    rng = random.Random(2)
    outcomes = {True: 0, False: 0}
    for _ in range(250):
        hidden = "".join(rng.sample(ALPHA, rng.randint(2, 6)))
        words = sort_under(random_words(rng, hidden, rng.randint(2, 8)), hidden)
        kind = rng.randrange(4)
        if kind == 0:  # swap two words
            i, j = rng.sample(range(len(words)), 2)
            words[i], words[j] = words[j], words[i]
        elif kind == 1:  # put a longer word right before its own prefix
            i = rng.randrange(len(words))
            words.insert(i, words[i] + rng.choice(hidden))
        elif kind == 2:  # no hidden order at all
            rng.shuffle(words)
        possible = brute_possible(words)
        outcomes[possible] += 1
        check(words, possible)
    assert min(outcomes.values()) >= 40, f"test bug: too few valid or invalid cases {outcomes}"


def test_full_alphabet():
    rng = random.Random(3)
    hidden = "".join(rng.sample(ALPHA, 26))
    words = sort_under(random_words(rng, hidden, 300, max_len=6), hidden)
    check(words, True)
    # One single-letter word per letter, in the hidden order, pins the order down completely.
    got = m.alien_order(list(hidden))
    assert got == hidden, f"alien_order({list(hidden)}) = {got!r}, expected {hidden!r}"
