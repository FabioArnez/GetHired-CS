import itertools
import random
import string
import time
from collections import deque

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def one_apart(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1


def brute_ladder(begin, end, word_list):
    """Reference: BFS comparing each word against every word in the list (O(N^2 * L))."""
    words = list(dict.fromkeys(word_list))
    if end not in words:
        return 0
    dist, queue = {begin: 1}, deque([begin])
    while queue:
        w = queue.popleft()
        if w == end:
            return dist[w]
        for u in words:
            if u not in dist and one_apart(w, u):
                dist[u] = dist[w] + 1
                queue.append(u)
    return 0


def letter_ladder(begin, end, word_list):
    """Second reference (fast): neighbours by trying every letter at every position."""
    words = set(word_list)
    if end not in words:
        return 0
    dist, queue = {begin: 1}, deque([begin])
    while queue:
        w = queue.popleft()
        if w == end:
            return dist[w]
        for i in range(len(w)):
            for ch in string.ascii_lowercase:
                u = w[:i] + ch + w[i + 1 :]
                if u in words and u not in dist:
                    dist[u] = dist[w] + 1
                    queue.append(u)
    return 0


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "..."


def check(begin, end, word_list, want=None):
    if want is None:
        want = brute_ladder(begin, end, word_list)
    got = m.ladder_length(begin, end, list(word_list))
    assert got == want, f"ladder_length({begin!r}, {end!r}, {short(word_list)}) = {got}, expected {want}"


def test_examples():
    check("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"], 5)
    check("hit", "cog", ["hot", "dot", "dog", "lot", "log"], 0)
    check("a", "c", ["a", "b", "c"], 2)


def test_end_word_one_step_away():
    check("hot", "dot", ["dot"], 2)


def test_no_ladder_even_though_end_is_listed():
    check("hit", "cog", ["hot", "cog"], 0)


def test_begin_word_in_the_list_and_duplicates():
    check("hot", "dog", ["hot", "dog", "dot", "dot", "hot"], 3)


def test_shortest_not_first_found():
    # A detour of 7 words (aaa aab abb bbb bbc bcc ccc) and a route of 5 words
    # (aaa aab acb acc ccc) exist; the answer is the shorter one.
    words = ["aab", "abb", "bbb", "bbc", "bcc", "ccc", "acb", "acc"]
    check("aaa", "ccc", words, 5)


def test_random_against_brute_force():
    rng = random.Random(1)
    alphabet = "abc"
    for _ in range(300):
        length = rng.randint(1, 4)
        pool = ["".join(p) for p in itertools.product(alphabet, repeat=length)]
        word_list = rng.sample(pool, rng.randint(1, len(pool)))
        begin = rng.choice(pool)
        end = rng.choice([w for w in pool if w != begin])
        check(begin, end, word_list)


def test_large_dense_dictionary_is_fast():
    # 5000 five-letter words over the letters a-f, and the end word is the one FARTHEST from
    # the begin word, so the search must explore almost everything. Comparing every pair of
    # words is ~25 million comparisons; buckets (or trying all 26 letters) need ~0.05s.
    rng = random.Random(2)
    pool = ["".join(p) for p in itertools.product("abcdef", repeat=5)]
    word_list = rng.sample(pool, 5000)
    begin = "aaaaa"
    words, dist, queue = set(word_list), {begin: 1}, deque([begin])
    while queue:  # full BFS from begin (trying every letter) to find the farthest word
        w = queue.popleft()
        for i in range(5):
            for ch in "abcdef":
                u = w[:i] + ch + w[i + 1 :]
                if u in words and u not in dist:
                    dist[u] = dist[w] + 1
                    queue.append(u)
    end = max((w for w in dist if w != begin), key=lambda w: (dist[w], w))
    want = letter_ladder(begin, end, word_list)
    assert want == dist[end] >= 5  # sanity check of the test itself
    start = time.perf_counter()
    got = m.ladder_length(begin, end, word_list)
    elapsed = time.perf_counter() - start
    assert got == want, f"ladder_length({begin!r}, {end!r}, <5000 words>) = {got}, expected {want}"
    assert elapsed < 0.5, f"took {elapsed:.2f}s for 5000 words; buckets (or trying 26 letters) need ~0.05s"
    if langs.compiled():
        # An end word that nothing reaches: comparing pairs then compares every word with all the others.
        for begin in ("aaaaa", "abcde", "fffff"):
            check(begin, "zzzzz", [*word_list[1:], "zzzzz"], 0)
