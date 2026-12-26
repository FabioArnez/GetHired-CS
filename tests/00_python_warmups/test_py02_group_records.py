import math
import random

from gymlib.loader import load_for

m = load_for(__file__)

RUNS = [
    {"model": "vit", "seed": 0, "acc": 0.9},
    {"model": "cnn", "seed": 0, "acc": 0.8},
    {"model": "vit", "seed": 1, "acc": 0.7},
]


def reference_group_by(records, key):
    out = {}
    for k in sorted({r[key] for r in records}):
        out[k] = [r for r in records if r[key] == k]
    return out


def test_group_by_examples():
    got = m.group_by(RUNS, "model")
    assert got == {"cnn": [RUNS[1]], "vit": [RUNS[0], RUNS[2]]}, f"got {got}"
    got = m.group_by(RUNS, "seed")
    assert got == {0: [RUNS[0], RUNS[1]], 1: [RUNS[2]]}, f"got {got}"


def test_group_by_sorted_plain_dict():
    got = m.group_by(RUNS, "model")
    assert list(got) == ["cnn", "vit"], f"keys must come out sorted, got {list(got)}"
    assert type(got) is dict, f"return a plain dict, not {type(got).__name__} (hint: dict(...) or a comprehension)"
    assert m.group_by([], "model") == {}


def test_invert_examples():
    got = m.invert({"ana": "paris", "bo": "rome", "cy": "paris"})
    assert got == {"paris": ["ana", "cy"], "rome": ["bo"]}, f"got {got}"
    got = m.invert({"z": "b", "y": "a", "x": "b"})
    assert list(got) == ["a", "b"], f"keys must come out sorted, got {list(got)}"
    assert got["b"] == ["x", "z"], f"each list must be sorted, got {got['b']}"
    assert type(got) is dict, f"return a plain dict, not {type(got).__name__}"
    assert m.invert({}) == {}


def test_mean_by_examples():
    got = m.mean_by(RUNS, "model", "acc")
    assert [(g, c) for g, c, _ in got] == [("cnn", 1), ("vit", 2)], f"got {got}"
    assert math.isclose(got[0][2], 0.8) and math.isclose(got[1][2], 0.8), f"got {got}"
    assert m.mean_by([], "model", "acc") == []


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(100):
        n = rng.randint(0, 30)
        recs = [{"g": rng.choice("dcbae"), "i": i, "x": rng.randint(-5, 5)} for i in range(n)]
        got = m.group_by(recs, "g")
        want = reference_group_by(recs, "g")
        assert got == want and list(got) == list(want), f"group_by on {recs}: got {got}, expected {want}"
        means = m.mean_by(recs, "g", "x")
        assert len(means) == len(want), f"mean_by: expected {len(want)} groups, got {means}"
        for (g, c, mu), (wg, rs) in zip(means, want.items()):
            assert g == wg and c == len(rs), f"mean_by: got {(g, c)}, expected {(wg, len(rs))}"
            assert math.isclose(mu, sum(r["x"] for r in rs) / len(rs)), f"mean of group {g}: got {mu}"
        mapping = {f"k{i}": rng.choice("xyz") for i in range(n)}
        inv = m.invert(mapping)
        want_inv = {v: sorted(k for k in mapping if mapping[k] == v) for v in sorted(set(mapping.values()))}
        assert inv == want_inv and list(inv) == list(want_inv), f"invert({mapping}) = {inv}, expected {want_inv}"
