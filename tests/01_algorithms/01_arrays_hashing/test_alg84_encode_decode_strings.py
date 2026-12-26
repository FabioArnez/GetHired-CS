import json
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def short(x, limit=300):
    r = repr(x)
    return r if len(r) <= limit else r[:limit] + "...(truncated)"


def check(strs):
    original = list(strs)
    enc = m.encode(strs)
    assert isinstance(enc, str), f"encode({short(original)}) must return a str, got {type(enc).__name__}"
    assert strs == original, f"encode modified its input: {short(original)} became {short(strs)}"
    got = m.decode(enc)
    assert isinstance(got, list), f"decode must return a list, got {type(got).__name__}"
    assert got == original, (
        f"decode(encode({short(original)})) = {short(got)}, expected the original list "
        f"(encoded string: {short(enc)})"
    )


def test_examples():
    check(["world", "model"])
    check(["", "3#abc", "#"])
    check([])
    check([""])


def test_empty_list_and_empty_strings_are_all_different():
    for strs in ([], [""], ["", ""], ["", "", ""], ["a", ""], ["", "a"]):
        check(strs)


def test_single_strings_of_every_small_shape():
    for s in ("a", " ", "ab", "hello world", "x" * 1000):
        check([s])


def test_strings_that_look_like_markers():
    check(["3#abc"])
    check(["#"])
    check(["##", "#", "###"])
    check(["0#", "1#", "10#"])
    check(["12", "3abc"])  # digits right before a length field
    check(["1#a1#b", "2#ab"])  # a whole encoding of another list, as a payload
    check(["123456789", "0", "00", "-1"])
    check(["5#world5#model"])


def test_separator_and_control_characters():
    check(["a,b", ",", ",,", ";", "|", ":", "/", "\\", "\\#"])
    check(["\n", "\r\n", "\t", "\0", "\0\0", "a\nb"])
    check(['"', "'", '""', "[]", "{}", "[\"a\", \"b\"]", "None"])


def test_unicode():
    check(["caf\u00e9", "na\u00efve"])  # accented letters
    check(["\U0001f600", "\U0001f600#\U0001f600", "3#\U0001f600\U0001f600\U0001f600"])  # emoji
    check(["\u4e2d\u6587", "\u0645\u0631\u062d\u0628\u0627", "\u00e9" * 50])  # CJK, Arabic, repeats
    check(["\U0001f468\u200d\U0001f469\u200d\U0001f467", "\u2028\u2029", "\ufeff"])  # ZWJ, separators, BOM


def test_does_not_use_a_library_serialiser():
    strs = ["world", "model", "a,b", "#"]
    enc = m.encode(list(strs))
    banned = {json.dumps(strs), json.dumps(strs, ensure_ascii=False), repr(strs), str(strs)}
    assert enc not in banned, (
        f"encode({strs!r}) = {enc!r} looks like json/repr output: design the framing yourself"
    )


def test_the_string_is_self_contained():
    # Encode several lists, change the originals, then decode in reverse order. This only works
    # if every encoded string carries all of its list's information.
    rng = random.Random(2)
    lists = []
    for _ in range(30):
        lists.append(["".join(rng.choice("ab#1") for _ in range(rng.randint(0, 5))) for _ in range(rng.randint(0, 6))])
    wants = [list(x) for x in lists]
    encoded = [m.encode(x) for x in lists]
    for x in lists:
        x.clear()
    for i in reversed(range(len(encoded))):
        total = sum(map(len, wants[i]))
        assert len(encoded[i]) >= total, (
            f"encode({short(wants[i])}) = {short(encoded[i])} is shorter than the {total} characters it must hold"
        )
        got = m.decode(encoded[i])
        assert got == wants[i], f"decode({short(encoded[i])}) = {short(got)}, expected {short(wants[i])}"


ALPHABET = list("0123456789#,;:| ab") + ["\n", "\0", "\\", '"', "\u00e9", "\U0001f600", "\u4e2d"]


def test_random_round_trips_over_an_adversarial_alphabet():
    rng = random.Random(1)
    for _ in range(400):
        strs = [
            "".join(rng.choice(ALPHABET) for _ in range(rng.choice([0, 0, 1, 2, 3, rng.randint(4, 25)])))
            for _ in range(rng.randint(0, 8))
        ]
        check(strs)


def test_large_input_is_linear_time():
    rng = random.Random(3)
    n = 100_000
    alphabet = list("0123456789#ab") + ["\u00e9", "\U0001f600"]
    strs = ["".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8))) for _ in range(n)]
    strs[n // 2] = "x" * 50_000  # one long string in the middle
    start = time.perf_counter()
    enc = m.encode(strs)
    got = m.decode(enc)
    elapsed = time.perf_counter() - start
    if got != strs:
        i = next((i for i, (a, b) in enumerate(zip(got, strs)) if a != b), min(len(got), n))
        raise AssertionError(
            f"round trip of {n} strings failed: got {len(got)} strings, first difference at index {i} "
            f"(expected {short(strs[i:i + 1])}, got {short(got[i:i + 1])})"
        )
    assert elapsed < 1.0, (
        f"encode + decode took {elapsed:.2f} s for {n} strings; a linear solution takes well under 0.1 s "
        "(avoid slicing off the front of the string or rebuilding it in a loop)"
    )
