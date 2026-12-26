import ast
import inspect
import random
import re
import sys
import zlib

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

# Whole multiples of this number all have the hash 0, so they share a bucket whatever the number of buckets.
# In C++ and Rust the hash of a number is the number itself: there it holds for every table of up to 2^20 buckets.
SAME_HASH = 2**20 if langs.compiled() else sys.hash_info.modulus
WORDS = ["pen", "ink", "cup", "hat", "jar", "key", "map", "nut", "owl", "pie", "rug", "sun", "tea", "van", "wax"]


class CountedKey:
    """A key that counts how often it is compared with ==. Its hash is the hash of its number."""

    comparisons = 0

    def __init__(self, number):
        self.number = number

    def __hash__(self):
        return hash(self.number)

    def __eq__(self, other):
        CountedKey.comparisons += 1
        return isinstance(other, CountedKey) and self.number == other.number

    def __repr__(self):
        return f"CountedKey({self.number})"


class NumbersOnly:
    """The learner's map in C++ or Rust, used like the one in Python.

    It has one type of key and one type of value, whole numbers. So a word, None or a list stands for a number of its
    own, and is translated back in the answers. A missing key is out_of_range in C++ (which arrives as a KeyError) and
    None in Rust.
    """

    def __init__(self):
        self.map = m.HashMap()
        self.meaning = {}  # number -> what it stands for

    def number(self, x):
        if isinstance(x, int):
            return x
        n = zlib.crc32(repr(x).encode()) >> 1  # always the same, and it fits in 32 bits with a sign
        assert self.meaning.setdefault(n, x) == x, f"the test needs another number for {x!r}"
        return n

    def value(self, key, got):
        if got is None:
            raise KeyError(key)
        return self.meaning.get(got, got)

    def __len__(self):
        return len(self.map)

    def __contains__(self, key):
        return self.number(key) in self.map

    def put(self, key, value):
        return self.map.put(self.number(key), self.number(value))

    def get(self, key):
        return self.value(key, self.map.get(self.number(key)))

    def remove(self, key):
        return self.value(key, self.map.remove(self.number(key)))

    def bucket_count(self):
        return self.map.bucket_count()

    def items(self):
        return [tuple(self.meaning.get(x, x) for x in pair) for pair in self.map.items()]


def new_map():
    return NumbersOnly() if langs.compiled() else m.HashMap()


def filled(pairs):
    table = new_map()
    for key, value in pairs:
        table.put(key, value)
    return table


def expected_buckets(n):
    """The number of buckets after n different keys were put into a new map."""
    buckets = 8
    for size in range(1, n + 1):
        if size * 4 > buckets * 3:
            buckets *= 2
    return buckets


def same_pairs(got, want):
    return sorted(got, key=repr) == sorted(want, key=repr)


BANNED = {"dict", "set", "frozenset", "defaultdict", "Counter", "OrderedDict"}
# The same in a C++ or Rust file. In Rust the learner's own class is called HashMap, so only the one of std is searched.
BANNED_TEXT = {
    "cpp": r"\b(?:unordered_)?(?:multi)?(?:map|set)\s*<",
    "rust": r"\bBTree(?:Map|Set)\b|\bHashSet\b|\bcollections\s*::\s*(?:\*|HashMap\b|\{[^}]*\bHashMap\b)",
}


def dict_or_set_uses():
    """Places in the learner's file that use the structure this lab builds."""
    found = []
    answer = getattr(m, "_gym_answer", None)
    if answer is not None:
        code = re.sub(r"//[^\n]*", "", answer.source.read_text())
        for hit in re.finditer(BANNED_TEXT[answer.lang], code):
            line = code.count("\n", 0, hit.start()) + 1
            found.append(f"line {line} uses `{' '.join(hit[0].rstrip('<').split())}`")
        return found
    for node in ast.walk(ast.parse(inspect.getsource(m))):
        if isinstance(node, (ast.Dict, ast.Set, ast.DictComp, ast.SetComp)):
            found.append(f"line {node.lineno} builds a dict or a set with braces")
        elif isinstance(node, ast.Name) and node.id in BANNED:
            found.append(f"line {node.lineno} uses `{node.id}`")
        elif isinstance(node, ast.alias) and node.name.split(".")[-1] in BANNED:
            found.append(f"an import brings in `{node.name}`")
    return found


# ----------------------------------------------------------------------------- step 1


def test_step1_a_new_map_is_empty():
    table = new_map()
    assert len(table) == 0, f"len of a new HashMap is {len(table)}, expected 0"


def test_step1_put_and_get():
    table = new_map()
    for n, (key, value) in enumerate([("pen", 3), ("ink", 1), (42, "answer"), (-7, [1, 2])], start=1):
        result = table.put(key, value)
        assert result is None, f"put({key!r}, {value!r}) returned {result!r}, expected None"
        assert len(table) == n, f"after {n} put(s) of different keys len is {len(table)}, expected {n}"
    got = [table.get("pen"), table.get("ink"), table.get(42), table.get(-7)]
    assert got == [3, 1, "answer", [1, 2]], f"get of 'pen', 'ink', 42 and -7 gave {got}, expected [3, 1, 'answer', [1, 2]]"


def test_step1_keys_that_share_a_bucket_are_all_kept():
    keys = [3, 11, 19, 27, 35]  # each leaves 3 when divided by 8
    table = filled((key, key * 10) for key in keys)
    got = [table.get(key) for key in keys]
    assert got == [30, 110, 190, 270, 350], (
        f"3, 11, 19, 27 and 35 all belong in bucket 3 of 8; after putting them, get gave {got}: "
        "a bucket must keep every pair that lands in it"
    )
    assert len(table) == 5, f"len is {len(table)} after 5 different keys"


def test_step1_keys_with_the_same_hash():
    keys = [k * SAME_HASH for k in range(40)]  # every one of them has the hash 0
    table = filled((key, -k) for k, key in enumerate(keys))
    wrong = [k for k, key in enumerate(keys) if table.get(key) != -k]
    assert not wrong, f"40 keys with the same hash: the keys number {wrong[:5]} came back with a wrong value"
    assert len(table) == 40, f"len is {len(table)} after 40 different keys with the same hash, expected 40"


@pytest.mark.not_for("cpp", "rust", reason="their keys are plain numbers, which cannot count comparisons")
def test_step1_a_lookup_scans_one_bucket_only():
    keys = [CountedKey(n) for n in range(8)]  # hashes 0 to 7: eight different buckets
    table = filled((key, key.number) for key in keys)
    CountedKey.comparisons = 0
    got = [table.get(key) for key in keys]
    assert got == list(range(8)), f"get of eight keys gave {got}"
    assert CountedKey.comparisons <= 8, (
        f"eight keys in eight different buckets: looking each one up took {CountedKey.comparisons} comparisons, "
        "expected at most 8. A lookup may scan only its own bucket. (Were the buckets made with `[[]] * 8`? "
        "That is one list with eight names.)"
    )


def test_step1_many_keys_against_a_dict():
    rng = random.Random(5)
    model = {}
    table = new_map()
    while len(model) < 300:
        key = rng.choice([rng.randint(-500, 500), rng.choice(WORDS) + str(rng.randint(0, 99))])
        if key not in model:
            model[key] = rng.randint(0, 9)
            table.put(key, model[key])
    assert len(table) == 300, f"len is {len(table)} after 300 different keys"
    wrong = [key for key in model if table.get(key) != model[key]]
    assert not wrong, f"wrong value for {len(wrong)} of 300 keys, for example {wrong[0]!r}"


def test_step1_two_maps_do_not_share_their_buckets():
    a, b = filled([("x", 1)]), filled([("y", 2), ("z", 3)])
    assert (len(a), len(b), a.get("x"), b.get("z")) == (1, 2, 1, 3), "two maps must each have their own buckets, made in __init__"


def test_step1_no_dict_and_no_set_in_the_file():
    table = filled([("a", 1)])
    assert table.get("a") == 1
    uses = dict_or_set_uses()
    assert not uses, "the map must be built from lists only, but " + "; ".join(uses)


# ----------------------------------------------------------------------------- step 2


def test_step2_put_on_an_existing_key_replaces_its_value():
    table = filled([("pen", 3), ("ink", 1)])
    table.put("pen", 9)
    assert table.get("pen") == 9, f"after put('pen', 3) and put('pen', 9), get('pen') is {table.get('pen')!r}, expected 9"
    assert len(table) == 2, f"replacing a value must not add a pair: len is {len(table)}, expected 2"
    for _ in range(50):
        table.put("ink", table.get("ink") + 1)
    assert (table.get("ink"), len(table)) == (51, 2), f"after 50 more puts on 'ink': value {table.get('ink')!r}, len {len(table)}"


def test_step2_replacing_in_a_shared_bucket_touches_one_pair():
    table = filled([(3, "a"), (11, "b"), (19, "c")])  # all in bucket 3 of 8
    table.put(11, "B")
    got = [table.get(3), table.get(11), table.get(19)]
    assert got == ["a", "B", "c"], f"after put(11, 'B') the keys 3, 11 and 19 give {got}, expected ['a', 'B', 'c']"
    assert len(table) == 3, f"len is {len(table)}, expected 3"


def test_step2_get_on_a_missing_key_raises_key_error():
    empty = new_map()
    with pytest.raises(KeyError):
        empty.get("pen")
    table = filled([("pen", 3), (3, "a"), (11, "b")])
    for missing in ("ink", 19, 4, None, ""):  # 19 shares a bucket with 3 and 11
        with pytest.raises(KeyError):
            table.get(missing)
            pytest.fail(f"get({missing!r}) returned a value for a key that was never put")
    assert len(table) == 3, f"a failed get changed len to {len(table)}"


def test_step2_in_asks_about_the_keys():
    table = filled([("pen", 3), (0, "zero"), (11, "b")])
    for key in ("pen", 0, 11):
        assert key in table, f"{key!r} was put, but `{key!r} in m` is False"
    for key in ("ink", 3, 19, "zero", 8):
        assert key not in table, f"{key!r} was never put as a key, but `{key!r} in m` is True"
    assert len(table) == 3, f"`in` must not change the map, but len is now {len(table)}"


def test_step2_none_and_zero_are_values_like_any_other():
    table = filled([("a", None), ("b", 0), ("c", "")])
    assert "a" in table and "b" in table and "c" in table, "a key whose value is None, 0 or '' is still in the map"
    got = [table.get("a"), table.get("b"), table.get("c")]
    assert got == [None, 0, ""], f"the values None, 0 and '' came back as {got}"
    table.put("a", None)
    assert len(table) == 3, f"put('a', None) on an existing key changed len to {len(table)}"


def test_step2_random_operations_against_a_dict():
    rng = random.Random(8)
    table, model = new_map(), {}
    for _ in range(800):
        key = rng.choice([rng.randint(0, 40), rng.choice(WORDS)])
        if rng.random() < 0.5:
            value = rng.randint(0, 99)
            table.put(key, value)
            model[key] = value
        elif key in model:
            assert key in table, f"{key!r} was put, but `in` says False"
            assert table.get(key) == model[key], f"get({key!r}) returned {table.get(key)!r}, expected {model[key]!r}"
        else:
            assert key not in table, f"{key!r} was never put, but `in` says True"
            with pytest.raises(KeyError):
                table.get(key)
        assert len(table) == len(model), f"len is {len(table)}, expected {len(model)}"


# ----------------------------------------------------------------------------- step 3


def test_step3_remove_returns_the_value_and_forgets_the_key():
    table = filled([("pen", 3), ("ink", 1), ("cup", 5)])
    got = table.remove("ink")
    assert got == 1, f"remove('ink') returned {got!r}, expected 1"
    assert "ink" not in table, "'ink' is still in the map after remove('ink')"
    assert len(table) == 2, f"len is {len(table)} after removing one of three pairs, expected 2"
    assert (table.get("pen"), table.get("cup")) == (3, 5), "remove('ink') damaged another pair"
    with pytest.raises(KeyError):
        table.get("ink")


def test_step3_remove_on_a_missing_key_raises_key_error():
    table = filled([("pen", 3), (3, "a")])
    for missing in ("ink", 11):
        with pytest.raises(KeyError):
            table.remove(missing)
    table.remove("pen")
    with pytest.raises(KeyError):
        table.remove("pen")
    assert len(table) == 1, f"len is {len(table)}, expected 1"
    with pytest.raises(KeyError):
        new_map().remove(0)


@pytest.mark.parametrize("gone", [3, 11, 19, 27])
def test_step3_remove_from_a_shared_bucket(gone):
    keys = [3, 11, 19, 27]  # all in bucket 3 of 8
    table = filled((key, str(key)) for key in keys)
    got = table.remove(gone)
    assert got == str(gone), f"remove({gone}) returned {got!r}, expected {str(gone)!r}"
    left = [key for key in keys if key != gone]
    assert [table.get(key) for key in left] == [str(key) for key in left], f"after remove({gone}) the keys {left} are damaged"
    assert gone not in table and len(table) == 3, f"after remove({gone}): `in` gives {gone in table}, len is {len(table)}"
    table.put(gone, "again")
    assert (table.get(gone), len(table)) == ("again", 4), f"putting {gone} back after removing it failed"


def test_step3_random_operations_against_a_dict():
    rng = random.Random(13)
    table, model = new_map(), {}
    for _ in range(1200):
        key = rng.choice([rng.randint(0, 30), rng.choice(WORDS), rng.randrange(6) * SAME_HASH])
        roll = rng.random()
        if roll < 0.45:
            value = rng.randint(0, 99)
            table.put(key, value)
            model[key] = value
        elif roll < 0.8:
            if key in model:
                got, want = table.remove(key), model.pop(key)
                assert got == want, f"remove({key!r}) returned {got!r}, expected {want!r}"
            else:
                with pytest.raises(KeyError):
                    table.remove(key)
        else:
            assert (key in table) == (key in model), f"`{key!r} in m` is {key in table}, expected {key in model}"
            if key in model:
                assert table.get(key) == model[key], f"get({key!r}) returned {table.get(key)!r}, expected {model[key]!r}"
        assert len(table) == len(model), f"len is {len(table)}, expected {len(model)}"


# ----------------------------------------------------------------------------- step 4


def test_step4_a_new_map_has_eight_buckets():
    assert new_map().bucket_count() == 8, f"a new map has {new_map().bucket_count()} buckets, expected 8"


def test_step4_the_seventh_pair_doubles_the_buckets():
    table = filled((key, key) for key in range(6))
    assert table.bucket_count() == 8, f"6 pairs fit in 8 buckets (6 is not more than 0.75 * 8), but there are {table.bucket_count()}"
    table.put(6, 6)
    assert table.bucket_count() == 16, f"with 7 pairs (more than 0.75 * 8) there must be 16 buckets, not {table.bucket_count()}"
    got = [table.get(key) for key in range(7)]
    assert got == list(range(7)), f"after growing, get of the keys 0 to 6 gave {got}: every pair must be put in its new bucket"


def test_step4_buckets_double_at_three_quarters_and_no_pair_is_lost():
    table = new_map()
    before = 8
    for n in range(1, 400):
        table.put(n * 7, n)
        want = expected_buckets(n)
        assert table.bucket_count() == want, f"with {n} pairs there are {table.bucket_count()} buckets, expected {want}"
        if want != before:  # the map has grown: is every pair still found?
            lost = [k for k in range(1, n + 1) if k * 7 not in table or table.get(k * 7) != k]
            assert not lost, f"after growing to {want} buckets, {len(lost)} of {n} keys are lost, for example {lost[0] * 7}"
            before = want
    assert len(table) == 399, f"len is {len(table)} after 399 different keys"


def test_step4_replacing_does_not_grow_and_removing_does_not_shrink():
    table = filled((key, 0) for key in "abcdef")
    for _ in range(40):
        table.put("a", 1)
    assert table.bucket_count() == 8, f"40 puts on an existing key grew the map to {table.bucket_count()} buckets"
    for key in "ghijklmnop":
        table.put(key, 0)
    assert table.bucket_count() == 32, f"16 pairs need 32 buckets, but there are {table.bucket_count()}"
    for key in "abcdefghijklmno":
        table.remove(key)
    assert table.bucket_count() == 32, f"remove must not change the number of buckets, but there are {table.bucket_count()}"
    assert (len(table), table.get("p")) == (1, 0), "the last pair was damaged by the removals"


def test_step4_string_keys_survive_growth():
    words = [f"{w}-{n}" for n in range(40) for w in WORDS]
    table = filled((w, len(w)) for w in words)
    lost = [w for w in words if w not in table or table.get(w) != len(w)]
    assert not lost, f"{len(lost)} of {len(words)} string keys are lost or wrong, for example {lost[0]!r}"
    assert table.bucket_count() == expected_buckets(len(words)), f"{len(words)} pairs: {table.bucket_count()} buckets"


@pytest.mark.not_for("cpp", "rust", reason="their keys are plain numbers, which cannot count comparisons")
def test_step4_lookups_stay_short_in_a_large_map():
    rng = random.Random(21)
    n = 3000
    keys = [CountedKey(number) for number in rng.sample(range(10**9), n)]
    table = new_map()
    for i, key in enumerate(keys):
        table.put(key, i)
        if i == 6:  # checked early: without growth the loop below would take very long
            assert table.bucket_count() == 16, f"7 pairs must make 16 buckets, but there are {table.bucket_count()}"
    CountedKey.comparisons = 0
    wrong = [i for i, key in enumerate(keys) if table.get(key) != i]
    assert not wrong, f"{len(wrong)} of {n} keys came back with a wrong value"
    per_lookup = CountedKey.comparisons / n
    assert CountedKey.comparisons <= 3 * n, (
        f"{n} lookups in a map of {n} pairs compared keys {CountedKey.comparisons} times, {per_lookup:.1f} per lookup. "
        "With at most 0.75 pairs per bucket it should be under 3: a lookup must scan one short bucket"
    )


def test_step4_a_map_of_many_keys_stays_fast():
    # A C++ or Rust answer that scans more than one short bucket is refused here for needing too much time.
    n = 25_000 if langs.compiled() else 2_000
    rng = random.Random(22)
    keys = rng.sample(range(-(10**9), 10**9), n)
    table = filled((key, i) for i, key in enumerate(keys))
    wrong = [i for i, key in enumerate(keys) if table.get(key) != i]
    assert not wrong, f"{len(wrong)} of {n} keys came back with a wrong value"
    assert len(table) == n, f"len is {len(table)} after {n} different keys"


# ----------------------------------------------------------------------------- step 5


def test_step5_items_of_an_empty_map():
    got = new_map().items()
    assert got == [], f"items() of an empty map returned {got!r}, expected []"


def test_step5_items_are_key_value_tuples():
    table = filled([("pen", 3), ("ink", 1), (7, None)])
    got = table.items()
    assert isinstance(got, list), f"items() must return a list, got {type(got).__name__}"
    assert all(isinstance(item, tuple) and len(item) == 2 for item in got), f"items() must hold (key, value) tuples, got {got}"
    want = [("pen", 3), ("ink", 1), (7, None)]
    assert same_pairs(got, want), f"items() returned {got}, expected the pairs {want} in any order"


def test_step5_items_follow_every_change():
    table = filled((key, str(key)) for key in [3, 11, 19, 4])
    table.put(11, "eleven")
    table.remove(3)
    want = [(11, "eleven"), (19, "19"), (4, "4")]
    assert same_pairs(table.items(), want), f"items() returned {table.items()}, expected {want} in any order"
    for key in range(100, 160):
        table.put(key, 0)
        want.append((key, 0))
    assert same_pairs(table.items(), want), "after the map grew, items() is missing pairs or lists a pair twice"
    assert len(table.items()) == len(table), f"items() has {len(table.items())} pairs but len is {len(table)}"


def test_step5_random_operations_against_a_dict():
    rng = random.Random(34)
    for _ in range(40):
        table, model = new_map(), {}
        for _ in range(rng.randint(0, 60)):
            key = rng.choice([rng.randint(0, 25), rng.choice(WORDS)])
            if rng.random() < 0.7:
                value = rng.randint(0, 9)
                table.put(key, value)
                model[key] = value
            elif key in model:
                table.remove(key)
                del model[key]
        want = list(model.items())
        assert same_pairs(table.items(), want), f"items() returned {table.items()}, expected {want} in any order"
