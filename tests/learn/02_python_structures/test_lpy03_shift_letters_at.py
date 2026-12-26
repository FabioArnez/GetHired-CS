import random
import time

from gymlib.loader import load_for

m = load_for(__file__)

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def brute(text, moves):
    for position, shift in moves:
        letter = ALPHABET[(ALPHABET.index(text[position]) + shift) % 26]
        text = text[:position] + letter + text[position + 1 :]  # a new string per move: fine for small inputs
    return text


def check(text, moves):
    got = m.shift_at(text, list(moves))
    want = brute(text, moves)
    assert got == want, f"shift_at({text!r}, {moves}) returned {got!r}, expected {want!r}"


def test_examples():
    check("cat", [(0, 1)])
    check("cat", [(2, 6), (0, 2)])
    check("xyz", [(1, 3)])
    check("abc", [(0, -1), (0, -1)])
    check("abc", [])


def test_wraps_round_past_z():
    check("z", [(0, 1)])
    check("wxyz", [(0, 4), (1, 4), (2, 4), (3, 4)])


def test_negative_shifts_wrap_round_before_a():
    check("a", [(0, -1)])
    check("abc", [(1, -2), (2, -3)])


def test_shifts_larger_than_the_alphabet():
    check("m", [(0, 26)])
    check("m", [(0, 53)])
    check("m", [(0, -79)])


def test_same_position_several_times():
    check("aaa", [(1, 1), (1, 1), (1, 1)])
    check("q", [(0, 5), (0, -5)])


def test_no_moves_and_empty_text():
    check("hello", [])
    check("", [])


def test_returns_a_string():
    got = m.shift_at("ab", [(1, 1)])
    assert isinstance(got, str), f"shift_at('ab', [(1, 1)]) returned {got!r}, expected the string 'ac' (join the list)"


def test_random_against_rebuilding_the_string():
    rng = random.Random(21)
    for _ in range(300):
        n = rng.randint(1, 8)
        text = "".join(rng.choice(ALPHABET) for _ in range(n))
        moves = [(rng.randrange(n), rng.randint(-30, 30)) for _ in range(rng.randint(0, 6))]
        check(text, moves)


def test_large_text_with_many_moves():
    n = 400_000
    text = "az" * (n // 2)
    moves = [(i, 1) for i in range(n)]  # every letter moves one place on: a -> b, z -> a
    start = time.perf_counter()
    got = m.shift_at(text, moves)
    elapsed = time.perf_counter() - start
    assert got == "ba" * (n // 2), f"wrong answer on {n} letters with one move each: expected 'ba' repeated"
    assert elapsed < 1.5, (
        f"shift_at took {elapsed:.2f} s on {n} letters and {n} moves, expected a fraction of a second: "
        "is a new string built for every move?"
    )
