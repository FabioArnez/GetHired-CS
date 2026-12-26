import random
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


def normalize(groups):
    """Order-independent form: each group sorted, then the list of groups sorted."""
    return sorted(sorted(g) for g in groups)


def brute_force(words):
    groups = []
    for w in words:
        for g in groups:
            if Counter(g[0]) == Counter(w):
                g.append(w)
                break
        else:
            groups.append([w])
    return groups


def check(words):
    got = m.group_anagrams(list(words))
    assert isinstance(got, list), f"expected a list of groups, got {type(got).__name__}"
    want = brute_force(words)
    assert normalize(got) == normalize(want), (
        f"group_anagrams({words}) = {got}, expected (in any order) {want}"
    )


def test_examples():
    check(["stop", "pots", "tops", "cat", "act", "dog"])
    assert normalize(m.group_anagrams([""])) == [[""]]
    assert normalize(m.group_anagrams(["a", "a"])) == [["a", "a"]]
    assert m.group_anagrams([]) == []


def test_counts_matter_not_just_letters():
    got = normalize(m.group_anagrams(["aab", "abb", "aba"]))
    assert got == [["aab", "aba"], ["abb"]], f"got {got}: 'aab' and 'abb' use the same letters with different counts"


def test_no_group_is_empty_and_every_word_is_used():
    words = ["ab", "ba", "abc", "", "", "cab", "z"]
    got = m.group_anagrams(words)
    assert all(g for g in got), f"empty group in {got}"
    assert sorted(w for g in got for w in g) == sorted(words), f"words lost or duplicated: {got}"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(200):
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 12))]
        check(words)


def test_many_words():
    rng = random.Random(2)
    base = ["".join(rng.choice("abcdefghij") for _ in range(8)) for _ in range(50)]
    words = []
    for w in base:
        for _ in range(100):
            letters = list(w)
            rng.shuffle(letters)
            words.append("".join(letters))
    got = m.group_anagrams(words)
    want = {}
    for w in words:
        want.setdefault("".join(sorted(w)), []).append(w)
    assert normalize(got) == normalize(want.values()), "wrong grouping on 5000 words"
