import random

from gymlib.loader import load_for

m = load_for(__file__)

PIECES = ["<unknown>", "a", "b", "c", "ab", "bc", "cab"]


def reference(text, pieces):
    ids = []
    while text:
        fitting = [i for i in range(1, len(pieces)) if text.startswith(pieces[i])]
        best = max(fitting, key=lambda i: len(pieces[i]), default=0)
        ids.append(best)
        text = text[len(pieces[best]) if best else 1 :]
    return ids


def check(text, pieces):
    kept = list(pieces)
    got = m.cut(text, pieces)
    want = reference(text, kept)
    assert got == want, f"cut({text!r}, {kept}) returned {got}, expected {want}"
    assert pieces == kept, f"cut({text!r}, {kept}) changed the table to {pieces}"


def test_examples():
    for text, want in (("abc", [4, 3]), ("bcab", [5, 4]), ("axxb", [1, 0, 0, 2])):
        got = m.cut(text, PIECES)
        assert got == want, f"cut({text!r}, {PIECES}) returned {got}, expected {want}"


def test_longest_piece_wins_wherever_it_stands_in_the_table():
    check("aaaa", ["?", "aaa", "a", "aa"])
    check("aaaa", ["?", "a", "aa", "aaa"])


def test_unknown_characters():
    check("xyz", PIECES)
    check("cax", PIECES)  # "ca" is the beginning of a piece, but not a piece


def test_stand_in_is_never_matched():
    check("a?b", ["?", "a", "b"])
    got = m.cut("ab", ["ab", "a", "b"])
    assert got == [1, 2], f"pieces[0] is only a name: cut('ab', ['ab', 'a', 'b']) returned {got}, expected [1, 2]"


def test_table_without_pieces_and_empty_text():
    check("ab", ["?"])
    check("", PIECES)


def test_random_texts():
    rng = random.Random(0)
    for _ in range(300):
        pool = {"".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 8))}
        pieces = ["?"] + sorted(pool, key=lambda p: rng.random())
        check("".join(rng.choice("abcd") for _ in range(rng.randint(1, 12))), pieces)
