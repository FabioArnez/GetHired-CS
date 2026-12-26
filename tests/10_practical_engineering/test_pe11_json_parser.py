import json
import math
import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def same(a, b):
    """Structural equality that also distinguishes True/1 and int/float."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return list(a) == list(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float):
        return a == b and math.copysign(1, a) == math.copysign(1, b)
    return a == b


def ok(text):
    want = json.loads(text)
    got = m.parse(text)
    assert same(got, want), f"parse({text!r}) = {got!r}, expected {want!r}"


def bad(text, pos=None):
    try:
        got = m.parse(text)
    except ValueError as e:
        assert not isinstance(e, NotImplementedError)
        digits = [int(t) for t in str(e).replace(",", " ").split() if t.isdigit()]
        assert digits, f"error for {text!r} must mention the position, got message {str(e)!r}"
        assert 0 <= digits[-1] <= len(text), f"position {digits[-1]} outside {text!r}"
        if pos is not None:
            assert digits[-1] == pos, f"parse({text!r}): expected position {pos}, message was {str(e)!r}"
        return
    raise AssertionError(f"parse({text!r}) should raise ValueError but returned {got!r}")


# ---------------- Level 1: scalars, numbers, whitespace ----------------

def test_level1_literals():
    for t in ["null", "true", "false", "  null", "true \n", "\t\r\n false \t"]:
        ok(t)
    assert m.parse("true") is True and m.parse("false") is False and m.parse("null") is None


def test_level1_integers():
    for t in ["0", "7", "-7", "-0", "123456789", "10", "-10", "12345678901234567890123456789"]:
        ok(t)
    assert type(m.parse("10")) is int and m.parse("-0") == 0


def test_level1_floats_and_exponents():
    for t in ["0.5", "-0.5", "3.14159", "1e5", "1E5", "1e+5", "1e-5", "2.5E-3", "-0.0", "0e0", "1.0", "100.25e2", "1e400"]:
        ok(t)
    assert type(m.parse("1e5")) is float and type(m.parse("1.0")) is float


def test_level1_bad_numbers():
    for t in ["01", "00", "-01", "+1", ".5", "1.", "-", "1e", "1e+", "--1", "0x10", "1.5.2", "-.5", "1e5.5", "NaN", "Infinity", "-Infinity"]:
        bad(t)


def test_level1_bad_literals():
    for t in ["nul", "tru", "True", "NULL", "nulll", "fals", "nan", "undefined"]:
        bad(t)


# ---------------- Level 2: strings ----------------

def test_level2_plain_strings():
    for t in ['""', '"abc"', '"hello world"', '  "x"  ', '"café 中文"', '"\U0001F600"']:
        ok(t)


def test_level2_simple_escapes():
    for t in [r'"\""', r'"\\"', r'"\/"', r'"\b"', r'"\f"', r'"\n"', r'"\r"', r'"\t"', r'"a\"b\\c\/d\ne"', r'"\\n"', r'"\\\\"', r'"\\\""']:
        ok(t)
    assert m.parse(r'"\\n"') == "\\n" and m.parse(r'"\n"') == "\n"


def test_level2_unicode_escapes():
    for t in [r'"A"', r'"é"', r'"é"', r'"中文"', r'"\u0000"', r'"aAb"', r'"ሴ5"']:
        ok(t)


def test_level2_surrogate_pairs():
    for t in [r'"😀"', r'"😀"', r'"x𝄞y"', r'"😀😀"']:
        ok(t)
    assert m.parse(r'"😀"') == "\U0001F600" and len(m.parse(r'"😀"')) == 1


def test_level2_lone_surrogates_kept():
    for t in [r'"\ud83d"', r'"\ude00"', r'"\ud83dx"', r'"\ud83dA"', r'"\ud83d😀"', r'"\ude00\ud83d"']:
        ok(t)


def test_level2_bad_strings():
    for t in ['"abc', '"', '"abc\\', '"a\nb"', '"a\tb"', '"\x01"', r'"\x41"', r'"\a"', r'"\u12"', r'"\u12G4"', r'"\u"',
              r'"\uD83D\u12"', "'single'", 'abc"', '"\\"']:
        bad(t)


# ---------------- Level 3: arrays and objects ----------------

def test_level3_arrays():
    for t in ["[]", "[ ]", "[1]", "[1,2,3]", " [ 1 , 2 ,\n 3 ] ", '[1, "a", null, true, false, 2.5]', "[[]]", "[[], [[]], [1, [2, [3]]]]", "[[1,2],[3,4]]"]:
        ok(t)


def test_level3_objects():
    for t in ["{}", "{ }", '{"a":1}', '{"a": 1, "b": [1, 2], "c": {"d": null}}', ' { "a" : 1 , "b" : 2 } ', '{"":0}',
              '{"a\\nb": "c\\u0041"}', '{"a": {"b": {"c": {}}}}', '{"k": [{"x": 1}, {"y": [2]}]}']:
        ok(t)


def test_level3_duplicate_keys_last_wins():
    assert m.parse('{"a": 1, "b": 2, "a": 3}') == {"a": 3, "b": 2}
    ok('{"a": 1, "a": {"x": []}}')


def test_level3_key_order_preserved():
    assert list(m.parse('{"z": 1, "a": 2, "m": 3}')) == ["z", "a", "m"]


def test_level3_bad_structures():
    for t in ["[", "]", "[1", "[1,", "[1 2]", "[1,,2]", "[,]", "[,1]", "[1]]", "{", "}", '{"a"', '{"a":', '{"a":1', '{"a":1,',
              '{"a" 1}', '{"a":1 "b":2}', '{a: 1}', "{1: 2}", "{'a': 1}", '{"a":,}', '{,}', '{"a":1}}', "[}", "{]", '[1}']:
        bad(t)


# ---------------- Level 4: errors and positions ----------------

def test_level4_trailing_commas():
    bad("[1,]")
    bad("[1, 2, ]")
    bad('{"a": 1,}')
    bad('{"a": 1, }')
    bad("[[1,],2]")


def test_level4_empty_input():
    for t in ["", " ", "\n\t ", "\r\n"]:
        bad(t)


def test_level4_trailing_garbage_position():
    bad("1 2", pos=2)
    bad("{} x", pos=3)
    bad("[] []", pos=3)
    bad("null!", pos=4)
    bad("01", pos=1)
    bad('"a" "b"', pos=4)
    bad("true false", pos=5)
    bad("[1]  ]", pos=5)
    bad("{}{}", pos=2)


def test_level4_other_error_positions():
    bad("[1, x]", pos=4)
    bad("[1 2]", pos=3)
    bad('{"a" 1}', pos=5)
    bad("  @", pos=2)
    bad("[1,]", pos=3)


def test_level4_non_json_extensions():
    for t in ["// c\n1", "/* c */ 1", "[1, 2 // c\n]", "'a'", "0x1", "﻿1", " 1", "1 ", "[1, 2,, 3]", "\x0b1", "\x0c1"]:
        bad(t)


def test_level4_never_index_error():
    docs = ['{"a": [1, 2, {"b": "c\\u00e9"}], "d": -1.5e3}', '["\\ud83d\\ude00", true, null]']
    for d in docs:
        for k in range(len(d)):
            try:
                m.parse(d[:k])
            except ValueError as e:
                assert not isinstance(e, NotImplementedError)
            except NotImplementedError:
                raise
            except Exception as e:  # noqa: BLE001
                raise AssertionError(f"parse({d[:k]!r}) raised {type(e).__name__}: {e}")


# ---------------- randomized comparison with json ----------------

def rand_str(rng):
    alphabet = ['a', 'Z', ' ', '"', '\\', '/', '\n', '\t', '\r', '\b', '\f', '\x00', '\x1f', 'é', '中', '\U0001F600', '\U0001D11E', '{', ']', ',', ':']
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))


def rand_value(rng, depth=0):
    r = rng.random()
    if depth >= 4 or r < 0.35:
        c = rng.randint(0, 5)
        if c == 0:
            return None
        if c == 1:
            return rng.random() < 0.5
        if c == 2:
            return rng.randint(-10**rng.randint(0, 20), 10**rng.randint(0, 20))
        if c == 3:
            return rng.uniform(-1, 1) * 10 ** rng.randint(-30, 30)
        if c == 4:
            return rng.choice([0.0, -0.0, 1.5, 1e100, 5e-324, 1e-7, 123456.789])
        return rand_str(rng)
    if r < 0.65:
        return [rand_value(rng, depth + 1) for _ in range(rng.randint(0, 4))]
    return {rand_str(rng): rand_value(rng, depth + 1) for _ in range(rng.randint(0, 4))}


def test_random_roundtrip_against_json():
    rng = random.Random(1)
    for _ in range(300):
        v = rand_value(rng)
        for kwargs in ({}, {"ensure_ascii": False}, {"indent": 2}, {"separators": (",", ":")}, {"indent": "\t", "ensure_ascii": False}):
            text = json.dumps(v, **kwargs)
            got = m.parse(text)
            assert same(got, json.loads(text)), f"parse mismatch on {text!r}: got {got!r}"


def test_random_corruptions_never_crash_and_agree_with_json():
    rng = random.Random(2)
    junk = ['"', ",", "]", "}", "[", "{", ":", "\\", "0", "-", ".", "e", " ", "\n", "x", "é"]
    for _ in range(400):
        text = json.dumps(rand_value(rng), ensure_ascii=rng.random() < 0.5)
        k = rng.randint(0, len(text))
        op = rng.randint(0, 2)
        if op == 0:
            text = text[:k] + rng.choice(junk) + text[k:]
        elif op == 1:
            text = text[:k] + text[k + 1:]
        else:
            text = text[:k]
        try:
            want = json.loads(text)
        except ValueError:
            bad(text)
        else:
            assert same(m.parse(text), want), f"parse({text!r}) disagrees with json.loads"


# ---------------- depth and size ----------------

def test_depth_100_nested():
    ok("[" * 100 + "]" * 100)
    ok('{"a":' * 100 + "1" + "}" * 100)


def test_large_input_is_linear():
    big = json.dumps([{"id": i, "name": "item%d" % i, "tags": ["a", "b"], "x": i / 7} for i in range(3000)])
    assert same(m.parse(big), json.loads(big))
    s = json.dumps("x" * 100_000 + "\\" * 5000)
    assert m.parse(s) == json.loads(s)
    arr = "[" + ",".join(["1"] * 50_000) + "]"
    assert m.parse(arr) == [1] * 50_000
