import random

from gymlib.loader import load_for

m = load_for(__file__)


def valid(s, lengths):
    """True if the pieces of these lengths, laid end to end, share no character."""
    owner = {}
    pos = 0
    for k, length in enumerate(lengths):
        for ch in s[pos:pos + length]:
            if owner.setdefault(ch, k) != k:
                return False
        pos += length
    return True


def brute(s):
    """Try every way to cut the string and keep the valid one with the most pieces (there is only one)."""
    n = len(s)
    if n == 0:
        return []
    best = [n]
    for mask in range(1 << (n - 1)):
        lengths, start = [], 0
        for i in range(n - 1):
            if mask >> i & 1:
                lengths.append(i + 1 - start)
                start = i + 1
        lengths.append(n - start)
        if len(lengths) > len(best) and valid(s, lengths):
            best = lengths
    return best


def check(s):
    got = m.piece_lengths(s)
    want = brute(s)
    assert got == want, f"piece_lengths({s!r}) returned {got!r}, expected {want!r}"


def test_examples():
    check("abacdd")
    check("abbacddce")
    check("abcab")
    check("xyz")
    check("Aa")
    check("")


def test_one_letter_reaches_over_everything():
    check("abcda")
    check("zabcz")
    check("aaaa")


def test_reach_is_remembered_past_a_letter_that_ends_early():
    # the b's end at index 2, but the a at index 0 reaches to index 4
    check("abbcad")
    # c is alone in the middle of a piece that a holds together
    check("acab")


def test_single_characters_and_repeats_at_the_end():
    check("a")
    check("ab")
    check("abb")
    check("aab")


def test_other_characters_than_letters():
    check("1 2 1")
    check("a-b-c")
    check("??!!")


def test_random_against_every_way_to_cut():
    rng = random.Random(5)
    for _ in range(400):
        n = rng.randint(0, 9)
        s = "".join(rng.choice("abcde") for _ in range(n))
        check(s)


def test_random_with_many_different_letters():
    rng = random.Random(6)
    for _ in range(300):
        n = rng.randint(1, 10)
        s = "".join(rng.choice("abcdefghijkl") for _ in range(n))
        check(s)


def test_large_input_in_one_pass():
    # 26 blocks, each made of one pair of letters used nowhere else: every block is one piece.
    # Looking up the last position with a scan of the string for every character would take far too long.
    blocks = []
    for k in range(26):
        a, b = chr(ord("a") + k), chr(ord("A") + k)
        blocks.append((a + b) * 2000)
    s = "".join(blocks)
    got = m.piece_lengths(s)
    assert got == [4000] * 26, f"26 blocks of 4000 characters each: expected [4000] * 26, got {str(got)[:80]}"
