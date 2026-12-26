import random
from collections import Counter

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


# The reference is a Counter of the words, and every question is answered by a pass over all of them.


def prefix_total(model, prefix):
    return sum(copies for word, copies in model.items() if word.startswith(prefix))


def completions(model, prefix):
    return sorted(word for word, copies in model.items() if copies > 0 and word.startswith(prefix))


def nodes_needed(model):
    """The root, and one node for every different prefix of the words that are in the model."""
    prefixes = {word[:i] for word, copies in model.items() if copies > 0 for i in range(1, len(word) + 1)}
    return 1 + len(prefixes)


def random_word(rng, letters, longest):
    return "".join(rng.choice(letters) for _ in range(rng.randint(1, longest)))


def filled(words):
    t = m.CountingTrie()
    for word in words:
        t.add(word)
    return t


EXAMPLE = ["cat", "car", "cat", "card", "do"]
RUST = langs.current() == "rust"  # no exceptions there: `add` returns True, or False for the word it refuses


def check_add_refuses_the_empty_string(t):
    if RUST:
        got = t.add("")
        assert got is False, f'add("") returned {got!r}, expected false'
    else:
        with pytest.raises(ValueError):
            t.add("")


@pytest.fixture
def child_reads(monkeypatch):
    """Counts how often the field `children` of the nodes is read, to tell a walk along one word from a walk
    over the tree. Usage: reads = child_reads(lambda: t.count("cat")) -> the number of reads that call made.
    Ask for this fixture BEFORE the trie is made, so that the trie is built from the counting nodes.
    The nodes of a C++ or Rust answer cannot be counted: the reads are always 0 there, and the tests with `large_trie`
    in their names show the cost instead."""

    class CountingNode(m.Node):
        reads = 0

        @property
        def children(self):
            CountingNode.reads += 1
            return self._children

        @children.setter
        def children(self, value):
            self._children = value

    monkeypatch.setattr(m, "Node", CountingNode)

    def count(action):
        CountingNode.reads = 0
        action()
        return CountingNode.reads

    return count


def crowded_trie(seed):
    """For the tests of time: many words over three letters, and how often to ask. An answer that walks over the tree, or
    over all the words, is refused for needing far more time than one that walks along one word."""
    rng = random.Random(seed)
    words = [random_word(rng, "abc", 11) for _ in range(20_000 if langs.compiled() else 1_000)]
    return filled(words), words, 5_000 if langs.compiled() else 100


def big_trie(rng, words=1500):
    """A trie of many words over the whole alphabet, and the Counter that mirrors it."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    model = Counter(random_word(rng, letters[:6], 7) for _ in range(words))
    t = m.CountingTrie()
    for word, copies in model.items():
        for _ in range(copies):
            t.add(word)
    return t, model


# ----------------------------------------------------------------------------- step 1


def test_step1_a_new_trie_holds_no_word():
    t = m.CountingTrie()
    for word in ["a", "cat", "zzz", ""]:
        assert t.count(word) == 0, f"count({word!r}) on a new trie is {t.count(word)!r}, expected 0"


def test_step1_add_and_count_example():
    t = m.CountingTrie()
    for word in EXAMPLE:
        result = t.add(word)
        want = True if RUST else None
        assert result is want, f"add({word!r}) returned {result!r}, expected {want}"
    for word, want in [("cat", 2), ("car", 1), ("card", 1), ("do", 1), ("cow", 0), ("dog", 0), ("at", 0)]:
        assert t.count(word) == want, f"after adding {EXAMPLE}, count({word!r}) is {t.count(word)!r}, expected {want}"


def test_step1_a_prefix_of_a_word_is_not_a_word():
    t = filled(["card"])
    for word in ["c", "ca", "car", "cards", "ard", ""]:
        assert t.count(word) == 0, (
            f"only 'card' was added, but count({word!r}) is {t.count(word)!r}, expected 0: the walk may arrive at "
            "a node, but no word ends there"
        )
    assert t.count("card") == 1, f"count('card') is {t.count('card')!r}, expected 1"


def test_step1_a_word_and_a_longer_word_through_it():
    t = filled(["car", "card", "car", "c"])
    got = [t.count(word) for word in ["c", "ca", "car", "card"]]
    assert got == [1, 0, 2, 1], f"after adding car, card, car, c: the counts of c, ca, car, card are {got}, expected [1, 0, 2, 1]"
    t = filled(["card", "car"])  # the longer word first
    got = [t.count(word) for word in ["car", "card"]]
    assert got == [1, 1], f"after adding card and then car: the counts of car and card are {got}, expected [1, 1]"


def test_step1_add_refuses_the_empty_string():
    t = filled(["at"])
    check_add_refuses_the_empty_string(t)
    assert t.count("") == 0, f"count('') is {t.count('')!r}, expected 0: the empty string is not a word"
    assert t.count("at") == 1, "a refused add must not change the trie"
    check_add_refuses_the_empty_string(m.CountingTrie())


def test_step1_two_tries_do_not_share_their_nodes():
    s, t = filled(["sun"]), filled(["sum", "sum"])
    assert (s.count("sun"), s.count("sum")) == (1, 0), "a word added to one trie showed up in another one"
    assert (t.count("sun"), t.count("sum")) == (0, 2), "a word added to one trie showed up in another one"


def test_step1_random_words_against_a_counter():
    rng = random.Random(31)
    for letters, longest in [("ab", 4), ("abc", 5), ("abcdefgh", 3)]:
        t, model, added = m.CountingTrie(), Counter(), []
        for _ in range(150):
            word = random_word(rng, letters, longest)
            t.add(word)
            model[word] += 1
            added.append(word)
            for probe in (word, word[:-1], word + letters[0], random_word(rng, letters, longest)):
                got = t.count(probe)
                assert got == model[probe], (
                    f"count({probe!r}) is {got!r}, expected {model[probe]}; the last words added: {added[-8:]}"
                )


def test_step1_add_and_count_follow_one_path(child_reads):
    t, model = big_trie(random.Random(32))
    for word in ["fade", "abcabca", "zebra", "a"]:
        used = child_reads(lambda: t.count(word))
        assert used <= 4 * len(word) + 4, (
            f"count({word!r}) on a trie of {sum(model.values())} words read `children` {used} times. "
            f"The walk needs one node per letter: about {len(word)} to {2 * len(word)} reads, whatever the trie holds"
        )
        used = child_reads(lambda: t.add(word))
        assert used <= 6 * len(word) + 6, (
            f"add({word!r}) on a trie of {sum(model.values())} words read `children` {used} times. "
            f"It needs one node per letter: about {2 * len(word)} to {3 * len(word)} reads, whatever the trie holds"
        )
        assert t.count(word) == model[word] + 1, f"after one more add({word!r}), count is {t.count(word)!r}, expected {model[word] + 1}"


def test_step1_count_in_a_large_trie_stays_fast():
    t, words, times = crowded_trie(41)
    want = Counter(words)
    for word in words[:times]:
        got = t.count(word)
        assert got == want[word], f"in a trie of {len(words)} words, count({word!r}) is {got!r}, expected {want[word]}"


# ----------------------------------------------------------------------------- step 2


def test_step2_count_prefix_example():
    t = filled(EXAMPLE)
    for prefix, want in [("ca", 4), ("car", 2), ("cat", 2), ("c", 4), ("d", 1), ("do", 1), ("", 5), ("card", 1)]:
        got = t.count_prefix(prefix)
        assert got == want, f"after adding {EXAMPLE}, count_prefix({prefix!r}) is {got!r}, expected {want}"


def test_step2_a_prefix_that_no_word_starts_with():
    t = filled(EXAMPLE)
    for prefix in ["x", "cab", "cards", "dog", "a", "at"]:
        got = t.count_prefix(prefix)
        assert got == 0, f"after adding {EXAMPLE}, count_prefix({prefix!r}) is {got!r}, expected 0"


def test_step2_an_empty_trie_and_the_empty_prefix():
    t = m.CountingTrie()
    assert t.count_prefix("") == 0, f"count_prefix('') on a new trie is {t.count_prefix('')!r}, expected 0"
    assert t.count_prefix("a") == 0, f"count_prefix('a') on a new trie is {t.count_prefix('a')!r}, expected 0"
    for n, word in enumerate(["b", "b", "ab", "b"], start=1):
        t.add(word)
        assert t.count_prefix("") == n, f"after {n} add(s), count_prefix('') is {t.count_prefix('')!r}, expected {n}: every copy counts"
    assert t.count_prefix("b") == 3, f"'b' was added three times, but count_prefix('b') is {t.count_prefix('b')!r}"


def test_step2_a_refused_add_counts_nowhere():
    t = filled(["at", "an"])
    check_add_refuses_the_empty_string(t)
    assert t.count_prefix("") == 2, f"after a refused add(''), count_prefix('') is {t.count_prefix('')!r}, expected 2"


def test_step2_random_words_against_a_counter():
    rng = random.Random(33)
    for letters, longest in [("ab", 4), ("abc", 5), ("abcdef", 3)]:
        t, model, added = m.CountingTrie(), Counter(), []
        for _ in range(150):
            word = random_word(rng, letters, longest)
            t.add(word)
            model[word] += 1
            added.append(word)
            for prefix in ("", word, word[:1], word[:-1], word + letters[-1], random_word(rng, letters, 2)):
                got, want = t.count_prefix(prefix), prefix_total(model, prefix)
                assert got == want, f"count_prefix({prefix!r}) is {got!r}, expected {want}; the last words added: {added[-8:]}"
            assert t.count(word) == model[word], f"count({word!r}) is {t.count(word)!r}, expected {model[word]}"


def test_step2_count_prefix_reads_one_number_and_walks_no_subtree(child_reads):
    t, model = big_trie(random.Random(34))
    for prefix in ["", "a", "fa", "abc"]:
        want = prefix_total(model, prefix)
        result = []
        used = child_reads(lambda: result.append(t.count_prefix(prefix)))
        assert result[0] == want, f"count_prefix({prefix!r}) is {result[0]!r}, expected {want}"
        assert used <= 4 * len(prefix) + 4, (
            f"count_prefix({prefix!r}) read `children` {used} times, and {want} words start with that prefix. The "
            f"answer is the number `passes` at the node of the prefix: walk {len(prefix)} step(s) and read it, "
            "do not add up what is below"
        )


def test_step2_count_prefix_in_a_large_trie_stays_fast():
    t, words, times = crowded_trie(42)
    want = {p: sum(word.startswith(p) for word in words) for p in ("", "a", "b")}
    for i in range(times):
        prefix = ("", "a", "b")[i % 3]
        got = t.count_prefix(prefix)
        assert got == want[prefix], f"in a trie of {len(words)} words, count_prefix({prefix!r}) is {got!r}, expected {want[prefix]}"


# ----------------------------------------------------------------------------- step 3


def test_step3_node_count_follows_the_adds():
    t = m.CountingTrie()
    assert t.node_count() == 1, f"node_count() of a new trie is {t.node_count()!r}, expected 1: the root"
    for word, want in [("cat", 4), ("car", 5), ("cat", 5), ("card", 6), ("do", 8), ("c", 8)]:
        t.add(word)
        assert t.node_count() == want, (
            f"after add({word!r}), node_count() is {t.node_count()!r}, expected {want}: "
            "a node is made only for a prefix that had no node yet"
        )


def test_step3_remove_example():
    t = filled(EXAMPLE)
    assert t.node_count() == 8, f"after adding {EXAMPLE}, node_count() is {t.node_count()!r}, expected 8"
    assert t.remove("cat") is True, "remove('cat') must return True: the trie holds two copies"
    assert (t.count("cat"), t.count_prefix("ca"), t.count_prefix(""), t.node_count()) == (1, 3, 4, 8), (
        "after removing one of two copies of 'cat': count('cat'), count_prefix('ca'), count_prefix('') and node_count() "
        f"should be 1, 3, 4, 8 but are {(t.count('cat'), t.count_prefix('ca'), t.count_prefix(''), t.node_count())}"
    )
    assert t.remove("cow") is False, "remove('cow') must return False: no such word"
    assert t.remove("card") is True, "remove('card') must return True"
    assert (t.count("card"), t.count("car"), t.node_count()) == (0, 1, 7), (
        "after remove('card'): the node of 'card' goes and the node of 'car' stays, because 'car' ends there. "
        f"count('card'), count('car'), node_count() should be 0, 1, 7 but are {(t.count('card'), t.count('car'), t.node_count())}"
    )
    assert t.remove("do") is True, "remove('do') must return True"
    assert (t.count_prefix("d"), t.node_count()) == (0, 5), (
        f"after remove('do'): the nodes of 'do' and 'd' go. count_prefix('d') and node_count() should be 0 and 5 "
        f"but are {(t.count_prefix('d'), t.node_count())}"
    )


@pytest.mark.parametrize("word", ["cow", "c", "ca", "cards", "dot", "at", "", "x"])
def test_step3_removing_a_word_that_is_not_there_changes_nothing(word):
    t = filled(EXAMPLE)
    got = t.remove(word)
    assert got is False, f"the trie holds {EXAMPLE}: remove({word!r}) returned {got!r}, expected False"
    state = ([t.count(w) for w in ["cat", "car", "card", "do"]], [t.count_prefix(p) for p in ["", "c", "ca", "car", "d"]], t.node_count())
    assert state == ([2, 1, 1, 1], [5, 4, 4, 2, 1], 8), (
        f"the trie holds {EXAMPLE}: after the refused remove({word!r}) the counts of cat, car, card, do are {state[0]} "
        f"(expected [2, 1, 1, 1]), count_prefix of '', c, ca, car, d is {state[1]} (expected [5, 4, 4, 2, 1]) and "
        f"node_count() is {state[2]} (expected 8). Find out whether the word is there before you change a count"
    )


def test_step3_remove_from_an_empty_trie():
    t = m.CountingTrie()
    assert t.remove("a") is False and t.remove("") is False, "remove on an empty trie must return False"
    assert t.node_count() == 1 and t.count_prefix("") == 0, "a refused remove must leave an empty trie empty"


def test_step3_a_node_goes_only_when_no_word_passes_through_it():
    t = filled(["car", "card"])  # the removed word is a prefix of another word: no node goes
    assert t.remove("car") is True
    assert (t.count("car"), t.count("card"), t.count_prefix("car"), t.node_count()) == (0, 1, 1, 5), (
        "car and card, then remove('car'): 'card' still needs every node. count('car'), count('card'), "
        f"count_prefix('car'), node_count() should be 0, 1, 1, 5 but are "
        f"{(t.count('car'), t.count('card'), t.count_prefix('car'), t.node_count())}"
    )
    t = filled(["car", "cards"])  # another word is a prefix of the removed word: the nodes below it go
    assert t.remove("cards") is True
    assert (t.count("car"), t.count_prefix("card"), t.node_count()) == (1, 0, 4), (
        "car and cards, then remove('cards'): the nodes of 'card' and 'cards' go. count('car'), count_prefix('card'), "
        f"node_count() should be 1, 0, 4 but are {(t.count('car'), t.count_prefix('card'), t.node_count())}"
    )
    t = filled(["tea", "ten"])  # two words share a beginning: the shared nodes stay
    assert t.remove("tea") is True
    assert (t.count("ten"), t.count_prefix("te"), t.node_count()) == (1, 1, 4), (
        "tea and ten, then remove('tea'): only the node of 'tea' goes. count('ten'), count_prefix('te'), node_count() "
        f"should be 1, 1, 4 but are {(t.count('ten'), t.count_prefix('te'), t.node_count())}"
    )
    t = filled(["in", "in", "in"])  # copies: the nodes stay until the last copy is gone
    for left, nodes in [(2, 3), (1, 3), (0, 1)]:
        assert t.remove("in") is True
        assert (t.count("in"), t.node_count()) == (left, nodes), (
            f"three copies of 'in': with {left} left, count('in') and node_count() should be {left} and {nodes} "
            f"but are {(t.count('in'), t.node_count())}"
        )
    assert t.remove("in") is False, "the fourth remove('in') must return False: no copy is left"


def test_step3_a_trie_can_be_emptied_and_used_again():
    words = ["on", "one", "once", "to", "too", "on"]
    t = filled(words)
    for word in ["one", "on", "too", "once", "on", "to"]:
        assert t.remove(word) is True, f"remove({word!r}) returned something else than True"
    assert t.node_count() == 1, f"every word was removed, so only the root is left, but node_count() is {t.node_count()!r}"
    assert t.count_prefix("") == 0, f"every word was removed, but count_prefix('') is {t.count_prefix('')!r}"
    t.add("once")
    assert (t.count("once"), t.count("on"), t.count_prefix("on"), t.node_count()) == (1, 0, 1, 5), (
        "after emptying the trie and add('once'): count('once'), count('on'), count_prefix('on'), node_count() "
        f"should be 1, 0, 1, 5 but are {(t.count('once'), t.count('on'), t.count_prefix('on'), t.node_count())}"
    )


def test_step3_random_operations_against_a_counter():
    rng = random.Random(35)
    for letters, longest in [("ab", 3), ("abc", 4), ("abcde", 3)]:
        t, model, log = m.CountingTrie(), Counter(), []
        for _ in range(250):
            word = random_word(rng, letters, longest)
            if rng.random() < 0.55:
                log.append(f"add({word!r})")
                t.add(word)
                model[word] += 1
            else:
                log.append(f"remove({word!r})")
                got, want = t.remove(word), model[word] > 0
                assert got is want, f"remove({word!r}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
                if want:
                    model[word] -= 1
            probe = random_word(rng, letters, longest)
            assert t.count(word) == model[word], f"count({word!r}) is {t.count(word)!r}, expected {model[word]}; last calls: {log[-6:]}"
            assert t.count(probe) == model[probe], f"count({probe!r}) is {t.count(probe)!r}, expected {model[probe]}; last calls: {log[-6:]}"
            for prefix in ("", word[:1], word[:-1], probe):
                got, want = t.count_prefix(prefix), prefix_total(model, prefix)
                assert got == want, f"count_prefix({prefix!r}) is {got!r}, expected {want}; last calls: {log[-6:]}"
            assert t.node_count() == nodes_needed(model), (
                f"node_count() is {t.node_count()!r}, expected {nodes_needed(model)}; last calls: {log[-6:]}"
            )


def test_step3_remove_follows_one_path_and_node_count_is_a_number(child_reads):
    t, model = big_trie(random.Random(36))
    result = []
    used = child_reads(lambda: result.append(t.node_count()))
    assert result[0] == nodes_needed(model), f"node_count() is {result[0]!r}, expected {nodes_needed(model)}"
    assert used <= 2, (
        f"node_count() read `children` {used} times on a tree of {result[0]} nodes. Keep the number in a field that "
        "add and remove update; do not walk the tree"
    )
    present = sorted(model)[:40]
    for word in present + ["zebra", "abcabcabc"]:
        want = model[word] > 0
        used = child_reads(lambda: result.append(t.remove(word)))
        assert result[-1] is want, f"remove({word!r}) returned {result[-1]!r}, expected {want}"
        assert used <= 8 * len(word) + 8, (
            f"remove({word!r}) read `children` {used} times; one or two walks along the word are enough, "
            f"about {2 * len(word)} to {4 * len(word)} reads"
        )
        if want:
            model[word] -= 1
    assert t.node_count() == nodes_needed(model), (
        f"after {len(present)} removals node_count() is {t.node_count()!r}, expected {nodes_needed(model)}"
    )


def test_step3_remove_and_node_count_in_a_large_trie_stay_fast():
    t, words, times = crowded_trie(43)
    for word in words[:times]:
        assert t.remove(word) is True, f"in a trie of {len(words)} words, remove({word!r}) did not return True"
        t.node_count()
    want = nodes_needed(Counter(words[times:]))
    assert t.node_count() == want, f"after {times} removals node_count() is {t.node_count()!r}, expected {want}"


# ----------------------------------------------------------------------------- step 4


def test_step4_complete_example():
    t = filled(EXAMPLE)
    for prefix, want in [
        ("ca", ["car", "card", "cat"]),
        ("car", ["car", "card"]),
        ("", ["car", "card", "cat", "do"]),
        ("d", ["do"]),
        ("card", ["card"]),
        ("cow", []),
        ("cards", []),
        ("x", []),
    ]:
        got = t.complete(prefix)
        assert got == want, f"after adding {EXAMPLE}, complete({prefix!r}) is {got!r}, expected {want}"


def test_step4_an_empty_trie_has_no_completions():
    t = m.CountingTrie()
    assert t.complete("") == [], f"complete('') on a new trie is {t.complete('')!r}, expected []"
    assert t.complete("a") == [], f"complete('a') on a new trie is {t.complete('a')!r}, expected []"


def test_step4_alphabetical_order_whatever_the_order_of_arrival():
    words = ["b", "ab", "a", "abc", "aa", "ba", "b", "aab", "c"]
    t = filled(words)
    want = ["a", "aa", "aab", "ab", "abc", "b", "ba", "c"]
    got = t.complete("")
    assert got == want, (
        f"after adding {words}, complete('') is {got!r}, expected {want}: a word comes before the longer words "
        "that start with it, and each word is listed once however often it was added"
    )
    assert t.complete("a") == ["a", "aa", "aab", "ab", "abc"], f"complete('a') is {t.complete('a')!r}"
    assert t.complete("b") == ["b", "ba"], f"complete('b') is {t.complete('b')!r}"


def test_step4_complete_returns_a_new_list_and_changes_nothing():
    t = filled(["tea", "ten", "tea"])
    first = t.complete("te")
    first.append("tent")
    assert t.complete("te") == ["tea", "ten"], f"changing the list that complete returned changed the trie: {t.complete('te')!r}"
    assert (t.count("tea"), t.count_prefix("te"), t.node_count()) == (2, 3, 5), "complete must not change the trie"


def test_step4_removed_words_are_not_completed():
    t = filled(["on", "one", "once", "on"])
    t.remove("one")
    assert t.complete("on") == ["on", "once"], f"after remove('one'), complete('on') is {t.complete('on')!r}, expected ['on', 'once']"
    t.remove("on")
    assert t.complete("") == ["on", "once"], f"one of two copies of 'on' is left, but complete('') is {t.complete('')!r}"
    t.remove("on")
    assert t.complete("") == ["once"], f"both copies of 'on' are gone, but complete('') is {t.complete('')!r}, expected ['once']"


def test_step4_random_operations_against_a_counter():
    rng = random.Random(37)
    for letters, longest in [("ab", 4), ("abc", 4), ("abcdef", 3)]:
        t, model, log = m.CountingTrie(), Counter(), []
        for _ in range(200):
            word = random_word(rng, letters, longest)
            if rng.random() < 0.6:
                log.append(f"add({word!r})")
                t.add(word)
                model[word] += 1
            else:
                log.append(f"remove({word!r})")
                if t.remove(word):
                    model[word] -= 1
            for prefix in ("", word[:1], word[:-1], word, random_word(rng, letters, 2)):
                got, want = t.complete(prefix), completions(model, prefix)
                assert got == want, f"complete({prefix!r}) is {got!r}, expected {want}; last calls: {log[-6:]}"


def test_step4_complete_looks_only_under_its_prefix(child_reads):
    t, model = big_trie(random.Random(38))
    for extra in ["zeta", "zest", "zen", "zest"]:
        t.add(extra)
        model[extra] += 1
    total = nodes_needed(model)
    for prefix, want in [("ze", ["zen", "zest", "zeta"]), ("zes", ["zest"]), ("zq", [])]:
        result = []
        used = child_reads(lambda: result.append(t.complete(prefix)))
        assert result[0] == want, f"complete({prefix!r}) is {result[0]!r}, expected {want}"
        assert used <= 60, (
            f"complete({prefix!r}) read `children` {used} times in a tree of {total} nodes, of which fewer than ten "
            "are under that prefix. Walk to the node of the prefix first, and look only at what hangs below it"
        )
    assert t.complete("") == completions(model, ""), "complete('') must list every different word in alphabetical order"


def test_step4_complete_in_a_large_trie_stays_fast():
    t, words, times = crowded_trie(44)
    for word in ["zeta", "zest", "zen", "zest"]:
        t.add(word)
    for _ in range(times):
        got = t.complete("ze")
        assert got == ["zen", "zest", "zeta"], f"in a trie of {len(words) + 4} words, complete('ze') is {got!r}, expected ['zen', 'zest', 'zeta']"
