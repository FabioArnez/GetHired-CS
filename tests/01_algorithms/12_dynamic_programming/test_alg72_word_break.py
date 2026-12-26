import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(s, words):
    """Plain recursion: try every word as the first piece (exponential; small inputs only)."""
    if s == "":
        return True
    return any(s.startswith(w) and brute(s[len(w) :], words) for w in words)


def check(s, words, want=None):
    original = list(words)
    if want is None:
        want = brute(s, original)
    got = m.word_break(s, words)
    assert got == want, f"word_break({s!r}, {original}) = {got}, expected {want}"
    assert words == original, "word_break must not modify `words`"


def test_examples():
    check("worldmodel", ["world", "model"], True)
    check("robotarm", ["robo", "robot", "tar", "arm"], True)
    check("planner", ["plan", "planne", "er"], False)
    check("aaaaaaab", ["a", "aa", "aaa"], False)


def test_greedy_traps():
    check("abcd", ["ab", "abc", "cd"], True)  # longest-first greedy fails
    check("robotarm", ["robo", "robot", "tar", "arm"], True)  # shortest-first greedy fails


def test_word_reuse_and_edges():
    check("", ["a"], True)
    check("a", ["a"], True)
    check("b", ["a"], False)
    check("abab", ["ab"], True)
    check("aba", ["ab"], False)


def test_random_against_brute_force():
    rng = random.Random(16)
    for _ in range(300):
        vocab = sorted({"".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))})
        if rng.random() < 0.5:  # build s from the vocabulary, then maybe corrupt one character
            s = "".join(rng.choice(vocab) for _ in range(rng.randint(0, 5)))
            if s and rng.random() < 0.5:
                i = rng.randrange(len(s))
                s = s[:i] + rng.choice("ab") + s[i + 1 :]
        else:
            s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 10)))
        check(s, vocab)


def test_exponential_trap():
    # Without memoization, recursion explores ~Fibonacci(200) splittings of the a's before failing.
    words = ["a", "aa", "aaa", "aaaa", "aaaaa"]
    check("a" * 200 + "b", words, False)
    check("a" * 200, words, True)
    check("b" + "a" * 200, words, False)


def test_long_string_many_words():
    rng = random.Random(17)
    vocab = sorted({"".join(rng.choice("abc") for _ in range(rng.randint(2, 20))) for _ in range(1000)})
    pieces = [rng.choice(vocab) for _ in range(40)]
    s = "".join(pieces)[:300]
    # Answer from an independent memoized search over suffixes.
    memo = {}

    def can(i):
        if i == len(s):
            return True
        if i not in memo:
            memo[i] = any(s.startswith(w, i) and can(i + len(w)) for w in vocab)
        return memo[i]

    check(s, vocab, can(0))
    check("".join(pieces[:12]), vocab, True)
