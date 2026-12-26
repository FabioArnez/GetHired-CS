import random

from gymlib.loader import load_for

m = load_for(__file__)


def reference_tokens(text):
    """Character loop, independent of any regex."""
    words, cur = [], []
    for ch in text.lower():
        if ("a" <= ch <= "z") or ("0" <= ch <= "9"):
            cur.append(ch)
        elif cur:
            words.append("".join(cur))
            cur = []
    if cur:
        words.append("".join(cur))
    return words


def reference_top_k(text, k):
    counts = {}
    for w in reference_tokens(text):
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


def test_tokenize_examples():
    assert m.tokenize("The cat, the HAT!") == ["the", "cat", "the", "hat"]
    assert m.tokenize("R2-D2 can't") == ["r2", "d2", "can", "t"]


def test_tokenize_edge_cases():
    assert m.tokenize("") == []
    assert m.tokenize("  ,;!  ") == []
    got = m.tokenize("\tNew\nlines\r\nand  tabs ")
    assert got == ["new", "lines", "and", "tabs"], f"whitespace of any kind separates words, got {got}"
    got = m.tokenize("snake_case x_y")
    assert got == ["snake", "case", "x", "y"], f"'_' is not a letter or digit, got {got}"


def test_word_counts_examples():
    assert dict(m.word_counts("the cat the hat")) == {"the": 2, "cat": 1, "hat": 1}
    assert dict(m.word_counts("")) == {}
    assert dict(m.word_counts("A a A.")) == {"a": 3}


def test_top_k_examples():
    assert m.top_k_words("b a c a b a", 2) == [("a", 3), ("b", 2)]
    assert m.top_k_words("pear fig apple fig", 3) == [("fig", 2), ("apple", 1), ("pear", 1)]


def test_top_k_ties_are_alphabetical():
    got = m.top_k_words("b a", 2)
    assert got == [("a", 1), ("b", 1)], (
        f"got {got}: equal counts must be ordered alphabetically "
        "(Counter.most_common keeps first-seen order instead)"
    )
    got = m.top_k_words("zeta beta zeta alpha beta", 2)
    assert got == [("beta", 2), ("zeta", 2)], f"got {got}"


def test_top_k_small_and_large_k():
    assert m.top_k_words("x y z", 0) == []
    assert m.top_k_words("", 3) == []
    got = m.top_k_words("one two two", 10)
    assert got == [("two", 2), ("one", 1)], f"k larger than the vocabulary returns everything, got {got}"


def test_random_against_reference():
    rng = random.Random(1)
    vocab = ["ant", "bee", "cat", "dog", "eel", "Fox", "g1", "h2o"]
    seps = [" ", "  ", ", ", "!", "\n", "-", "..."]
    for _ in range(200):
        n = rng.randint(0, 40)
        text = "".join(rng.choice(vocab) + rng.choice(seps) for _ in range(n))
        k = rng.randint(0, 9)
        assert m.tokenize(text) == reference_tokens(text), f"tokenize({text!r})"
        got = m.top_k_words(text, k)
        want = reference_top_k(text, k)
        assert got == want, f"top_k_words({text!r}, {k}) = {got}, expected {want}"
