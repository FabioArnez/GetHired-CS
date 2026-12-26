import functools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def make_runs():
    return [m.Run("cnn", 0.875, 300), m.Run("vit", 0.9, 100), m.Run("mlp", 0.875, 100)]


def names(runs):
    return [r.name for r in runs]


def cmp_rank(a, b):
    """Explicit comparator for score desc, name asc (an independent reference)."""
    if a.score != b.score:
        return -1 if a.score > b.score else 1
    if a.name != b.name:
        return -1 if a.name < b.name else 1
    return 0


def cmp_name_desc_score_asc(a, b):
    if a.name != b.name:
        return -1 if a.name > b.name else 1
    if a.score != b.score:
        return -1 if a.score < b.score else 1
    return 0


def test_examples():
    runs = make_runs()
    assert names(m.rank_runs(runs)) == ["vit", "cnn", "mlp"]
    assert names(m.sort_by_name_desc_score_asc(runs)) == ["vit", "mlp", "cnn"]
    assert m.leaderboard(runs, 2) == ["1. vit 0.900", "2. cnn 0.875"]
    assert m.sort_in_place_by_steps(runs) is None
    assert names(runs) == ["vit", "mlp", "cnn"]


def test_sorted_functions_do_not_modify_input():
    runs = make_runs()
    before = list(runs)
    out = m.rank_runs(runs)
    assert runs == before, "rank_runs must not modify its input (use sorted, not .sort)"
    assert out is not runs, "rank_runs must return a new list"
    out = m.sort_by_name_desc_score_asc(runs)
    assert runs == before, "sort_by_name_desc_score_asc must not modify its input"
    assert out is not runs


def test_in_place_is_stable_and_returns_none():
    runs = [m.Run(f"r{i}", 0.5, steps) for i, steps in enumerate([3, 1, 3, 2, 1, 3])]
    same_list = runs
    result = m.sort_in_place_by_steps(runs)
    assert result is None, "an in-place sort returns None (like list.sort)"
    assert runs is same_list
    assert names(runs) == ["r1", "r4", "r3", "r0", "r2", "r5"], (
        f"got {names(runs)}: equal steps must keep their original order (stable sort)"
    )


def test_name_desc_score_asc_with_ties():
    runs = [m.Run("b", 0.3, 0), m.Run("a", 0.1, 1), m.Run("b", 0.1, 2), m.Run("b", 0.3, 3), m.Run("c", 0.2, 4)]
    got = [(r.name, r.score, r.steps) for r in m.sort_by_name_desc_score_asc(runs)]
    want = [("c", 0.2, 4), ("b", 0.1, 2), ("b", 0.3, 0), ("b", 0.3, 3), ("a", 0.1, 1)]
    assert got == want, f"got {got}, expected {want}"


def test_leaderboard_edges():
    runs = make_runs()
    assert m.leaderboard(runs, 0) == []
    assert m.leaderboard([], 3) == []
    assert m.leaderboard(runs, 10) == ["1. vit 0.900", "2. cnn 0.875", "3. mlp 0.875"]


def test_random_against_comparators():
    rng = random.Random(1)
    for _ in range(200):
        runs = [
            m.Run(rng.choice(["ada", "bert", "clip", "dino"]), rng.choice([0.1, 0.25, 0.5, 0.75]), i)
            for i in range(rng.randint(0, 12))
        ]
        got = [(r.name, r.score, r.steps) for r in m.rank_runs(runs)]
        want = [(r.name, r.score, r.steps) for r in sorted(runs, key=functools.cmp_to_key(cmp_rank))]
        assert got == want, f"rank_runs: got {got}, expected {want}"
        got = [(r.name, r.score, r.steps) for r in m.sort_by_name_desc_score_asc(runs)]
        want = [(r.name, r.score, r.steps) for r in sorted(runs, key=functools.cmp_to_key(cmp_name_desc_score_asc))]
        assert got == want, f"sort_by_name_desc_score_asc: got {got}, expected {want}"
