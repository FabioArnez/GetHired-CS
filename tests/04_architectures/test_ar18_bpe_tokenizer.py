import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

CORPUS = (
    "the cat sat on the mat. the cat ate the rat. "
    "a tokenizer merges the most frequent pairs of bytes, then merges the merges. "
) * 8 + "Unicode too: café, naïve, 東京, 🙂🙂."


def brute_pair_counts(ids):
    out = {}
    for i in range(len(ids) - 1):
        out[(ids[i], ids[i + 1])] = out.get((ids[i], ids[i + 1]), 0) + 1
    return out


def trained(text=CORPUS, vocab_size=300):
    tok = m.BPETokenizer()
    tok.train(text, vocab_size)
    return tok


# ----------------------------------------------------------------------------- building blocks


def test_get_pair_counts_examples():
    assert m.get_pair_counts([1, 2, 3, 1, 2]) == {(1, 2): 2, (2, 3): 1, (3, 1): 1}
    assert m.get_pair_counts([1, 1, 1]) == {(1, 1): 2}, "overlapping occurrences must both be counted"
    assert m.get_pair_counts([]) == {}
    assert m.get_pair_counts([7]) == {}


def test_get_pair_counts_random():
    rng = random.Random(0)
    for _ in range(20):
        ids = [rng.randrange(4) for _ in range(rng.randrange(0, 30))]
        assert m.get_pair_counts(ids) == brute_pair_counts(ids), f"ids={ids}"


def test_merge_examples():
    assert m.merge([1, 2, 3, 1, 2], (1, 2), 99) == [99, 3, 99]
    assert m.merge([1, 1, 1], (1, 1), 9) == [9, 1], "left to right, non-overlapping"
    assert m.merge([1, 1, 1, 1], (1, 1), 9) == [9, 9]
    assert m.merge([1, 2, 3], (3, 1), 9) == [1, 2, 3], "no occurrence: unchanged"
    assert m.merge([], (1, 2), 9) == []
    ids = [4, 5, 4, 5]
    m.merge(ids, (4, 5), 6)
    assert ids == [4, 5, 4, 5], "merge must return a new list and leave its input unchanged"


# ----------------------------------------------------------------------------- training


def test_train_hand_checked_merges_and_tie_break():
    tok = trained("aaabdaaabac", vocab_size=300)
    got = list(tok.merges.items())
    want = [((97, 97), 256), ((256, 97), 257), ((257, 98), 258)]
    assert got == want, (
        f"merges {got}, expected {want}. Step 2 is a tie between (256, 97) and (97, 98), both twice: "
        "the pair whose first occurrence is leftmost, (256, 97), wins. Training stops when no pair occurs twice."
    )
    assert tok.vocab[256] == b"aa" and tok.vocab[257] == b"aaa" and tok.vocab[258] == b"aaab"
    assert len(tok.vocab) == 259


def test_train_respects_vocab_size():
    tok = trained("aaabdaaabac", vocab_size=257)
    assert list(tok.merges.items()) == [((97, 97), 256)]
    tok = trained(CORPUS, vocab_size=280)
    assert len(tok.vocab) == 280, f"a repetitive corpus has enough pairs: expected 280 entries, got {len(tok.vocab)}"
    assert sorted(tok.merges.values()) == list(range(256, 280)), "new ids must be 256, 257, ... in order"
    for (a, b), idx in tok.merges.items():
        assert tok.vocab[idx] == tok.vocab[a] + tok.vocab[b], f"vocab[{idx}] must be the bytes of {a} + {b}"
    assert trained(CORPUS, vocab_size=256).merges == {}, "vocab_size = 256 means no merges"


def test_train_rejects_small_vocab():
    with pytest.raises(ValueError):
        trained("hello", vocab_size=100)


def test_train_twice_starts_from_scratch():
    tok = m.BPETokenizer()
    tok.train(CORPUS, 300)
    tok.train("aaabdaaabac", 300)
    assert list(tok.merges.values()) == [256, 257, 258] and len(tok.vocab) == 259


# ----------------------------------------------------------------------------- encode / decode


def test_encode_applies_merges_in_learned_order():
    tok = trained("aaabdaaabac", vocab_size=300)
    assert tok.encode("aaabdaaabac") == [258, 100, 258, 97, 99]
    assert tok.encode("aaaab") == [256, 256, 98], (
        "merge 256 = (a, a) is learned first, so it is applied first everywhere; "
        "greedy longest-match would give [257, 97, 98]"
    )
    assert tok.encode("") == [] and tok.encode("a") == [97]
    assert tok.decode([258, 99]) == "aaabc"


def test_round_trip_on_arbitrary_unicode():
    tok = trained()
    samples = [
        "",
        "the cat sat on the mat.",
        "Grüße aus Zürich, naïve café",
        "東京と大阪の天気 🙂🌧️",
        "emoji with modifiers 👋🏽👩‍💻 and flags 🇫🇷",
        "tabs\tand\nnewlines\r\n",
        "Ελληνικά, русский, العربية, हिन्दी",
    ]
    rng = random.Random(0)
    ranges = [(0x20, 0x7E), (0xA0, 0x24F), (0x370, 0x3FF), (0x4E00, 0x4FFF), (0x1F300, 0x1F64F)]
    for _ in range(30):
        lo, hi = rng.choice(ranges)
        samples.append("".join(chr(rng.randint(lo, hi)) for _ in range(rng.randint(1, 25))))
    for s in samples:
        ids = tok.encode(s)
        assert all(isinstance(i, int) and 0 <= i < len(tok.vocab) for i in ids)
        assert tok.decode(ids) == s, f"round trip failed for {s!r}: got {tok.decode(ids)!r}"


def test_encode_compresses_and_decode_never_raises():
    tok = trained()
    raw = len(CORPUS.encode("utf-8"))
    n = len(tok.encode(CORPUS))
    assert n < 0.5 * raw, f"{raw} bytes -> {n} tokens; 44 merges on this repetitive corpus should halve it"
    unseen = "the rat sat on the cat."
    assert len(tok.encode(unseen)) < len(unseen.encode("utf-8")), "merges should also shorten similar unseen text"
    assert tok.decode([0xE6]) == "�", "a lone lead byte must decode to U+FFFD (errors='replace'), not raise"
    assert m.BPETokenizer().decode(list("hi".encode())) == "hi", "decode works on the byte vocabulary before training"
