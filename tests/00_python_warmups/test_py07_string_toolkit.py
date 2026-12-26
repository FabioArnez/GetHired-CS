import random
import re

from gymlib.loader import load_for

m = load_for(__file__)


def test_reverse_words():
    assert m.reverse_words("  the sky   is blue ") == "blue is sky the"
    assert m.reverse_words("one") == "one"
    assert m.reverse_words("") == ""
    assert m.reverse_words("   ") == ""
    got = m.reverse_words("a\tb\nc")
    assert got == "c b a", f"tabs and newlines are whitespace too, got {got!r}"


def test_is_palindrome():
    assert m.is_palindrome("Never odd or even!") is True
    assert m.is_palindrome("ab_a") is True
    assert m.is_palindrome("abc") is False
    assert m.is_palindrome("") is True
    assert m.is_palindrome(".,!") is True, "nothing left after cleaning: empty string, a palindrome"
    assert m.is_palindrome("0P") is False, "digits count: '0p' reversed is 'p0'"
    assert m.is_palindrome("Aa") is True, "comparison ignores case"


def test_first_unique_index():
    assert m.first_unique_index("swiss") == 1
    assert m.first_unique_index("aabb") == -1
    assert m.first_unique_index("") == -1
    assert m.first_unique_index("z") == 0
    assert m.first_unique_index("abab c") == 4, "the space is a character too"


def test_run_length_encode():
    assert m.run_length_encode("aaabccdddd") == "a3b1c2d4"
    assert m.run_length_encode("") == ""
    assert m.run_length_encode("abca") == "a1b1c1a1", "runs are contiguous: 'a' appears as two separate runs"
    assert m.run_length_encode("x" * 12) == "x12", "run lengths can have several digits"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        s = "".join(rng.choice("aAbB ,.c") for _ in range(rng.randint(0, 12)))
        words = [w for w in re.split(r"\s+", s) if w]
        assert m.reverse_words(s) == " ".join(words[::-1]), f"reverse_words({s!r})"
        cleaned = [c.lower() for c in s if c.isalnum()]
        assert m.is_palindrome(s) == (cleaned == cleaned[::-1]), f"is_palindrome({s!r})"
        want = next((i for i, c in enumerate(s) if s.count(c) == 1), -1)
        assert m.first_unique_index(s) == want, f"first_unique_index({s!r}) should be {want}"
        runs = "".join(rng.choice("ab") * rng.randint(1, 3) for _ in range(rng.randint(0, 5)))
        enc = m.run_length_encode(runs)
        decoded = "".join(ch * int(n) for ch, n in re.findall(r"(\D)(\d+)", enc))
        assert decoded == runs, f"run_length_encode({runs!r}) = {enc!r} does not decode back"
        want = "".join(f"{mt.group()[0]}{len(mt.group())}" for mt in re.finditer(r"(.)\1*", runs))
        assert enc == want, f"run_length_encode({runs!r}) = {enc!r}, expected {want!r} (merge each maximal run)"
