import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def test_examples():
    t = m.Trie()
    t.insert("jepa")
    assert t.search("jepa") is True
    assert t.search("jep") is False, "'jep' is only a prefix of an inserted word, not a word"
    assert t.starts_with("jep") is True
    t.insert("jet")
    assert t.starts_with("je") is True
    assert t.search("je") is False
    assert t.search("jet") is True


def test_empty_trie():
    t = m.Trie()
    assert t.search("a") is False
    assert t.starts_with("a") is False


def test_word_is_a_prefix_of_itself():
    t = m.Trie()
    t.insert("apple")
    assert t.starts_with("apple") is True
    assert t.starts_with("apples") is False
    assert t.search("apples") is False


def test_word_that_is_a_prefix_of_another():
    t = m.Trie()
    t.insert("app")
    t.insert("apple")
    assert t.search("app") and t.search("apple")
    assert not t.search("appl"), "'appl' lies on the path to 'apple' but was never inserted"
    t2 = m.Trie()
    t2.insert("apple")
    t2.insert("app")  # inserting the shorter word second must mark it as a word
    assert t2.search("app") and t2.search("apple")


def test_duplicates_and_single_letters():
    t = m.Trie()
    t.insert("a")
    t.insert("a")
    assert t.search("a") and t.starts_with("a")
    assert not t.search("b") and not t.starts_with("b")


def test_separate_instances_do_not_share_state():
    t1, t2 = m.Trie(), m.Trie()
    t1.insert("robot")
    assert not t2.search("robot") and not t2.starts_with("r"), (
        "a word inserted into one Trie shows up in another: is a dict shared at class level?"
    )


def test_random_against_a_set():
    rng = random.Random(27)
    for _ in range(20):
        t, words = m.Trie(), set()
        for _ in range(200):
            s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
            op = rng.random()
            if op < 0.4:
                t.insert(s)
                words.add(s)
            elif op < 0.7:
                want = s in words
                assert t.search(s) == want, f"search({s!r}) = {not want}, expected {want}; words = {sorted(words)}"
            else:
                want = any(w.startswith(s) for w in words)
                got = t.starts_with(s)
                assert got == want, f"starts_with({s!r}) = {got}, expected {want}; words = {sorted(words)}"


def test_many_words_are_fast():
    rng = random.Random(28)
    words = ["".join(rng.choice("abcdefghij") for _ in range(rng.randint(5, 20))) for _ in range(15_000)]
    queries = [w[: rng.randint(1, len(w))] for w in words[:7_500]]
    queries += ["".join(rng.choice("abcdefghij") for _ in range(8)) for _ in range(7_500)]
    start = time.perf_counter()
    t = m.Trie()
    for w in words:
        t.insert(w)
    hits = sum(t.starts_with(q) for q in queries)
    found = sum(t.search(w) for w in words[:5_000])
    elapsed = time.perf_counter() - start
    prefixes = {w[:k] for w in words for k in range(1, len(w) + 1)}  # every prefix of every word
    want_hits = sum(q in prefixes for q in queries)
    assert found == 5_000, "search must find every inserted word"
    assert hits == want_hits, f"{hits} of the prefix queries matched, expected {want_hits}"
    assert elapsed < 1.5, (
        f"15000 inserts + 20000 queries took {elapsed:.1f} s: each operation should cost O(len(word)), "
        "not O(number of stored words)"
    )
