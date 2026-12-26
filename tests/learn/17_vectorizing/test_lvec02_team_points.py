import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(counts, value, member):
    matches, events, players = counts.shape
    teams = member.shape[1]
    out = np.zeros((matches, teams))
    for k in range(matches):
        for t in range(teams):
            for p in range(players):
                for e in range(events):
                    out[k, t] += counts[k, e, p] * value[k, e] * member[p, t]
    return out


def check(counts, value, member):
    counts, value, member = np.array(counts), np.array(value), np.array(member)
    kept = counts.copy(), value.copy(), member.copy()
    got = m.team_points(counts, value, member)
    want = reference(*kept)
    shapes = f"counts {counts.shape}, value {value.shape}, member {member.shape}"
    assert np.shape(got) == want.shape, f"{shapes}: the result has shape {np.shape(got)}, expected {want.shape}"
    assert np.allclose(got, want), (
        f"counts={kept[0].tolist()}, value={kept[1].tolist()}, member={kept[2].tolist()}: "
        f"returned {np.asarray(got).tolist()}, expected {want.tolist()}"
    )
    for name, now, before in zip(("counts", "value", "member"), (counts, value, member), kept):
        assert np.array_equal(now, before), f"team_points changed its input `{name}`"


def test_example():
    check([[[2, 0, 1], [1, 3, 0]]], [[1, 10]], [[1, 0], [0, 1], [1, 0]])


def test_value_differs_between_matches():
    # the same counts in both matches, but every event is worth twice as much in the second
    once = [[2, 0, 1, 1], [1, 3, 0, 0], [0, 0, 5, 2]]
    check([once, once], [[1, 10, 3], [2, 20, 6]], [[1, 0], [0, 1], [1, 0], [0, 1]])


def test_player_in_several_teams_or_in_none():
    check([[[1, 2, 4]]], [[1]], [[1, 1, 0], [1, 0, 0], [0, 0, 0]])


def test_equal_lengths_do_not_hide_a_swapped_axis():
    rng = np.random.default_rng(1)
    check(rng.integers(0, 9, size=(3, 3, 3)), rng.integers(1, 9, size=(3, 3)), rng.integers(0, 2, size=(3, 3)))


def test_random_tournaments():
    rng = np.random.default_rng(2)
    for _ in range(60):
        matches, events, players, teams = rng.integers(1, 6, size=4)
        check(
            rng.integers(0, 5, size=(matches, events, players)),
            rng.integers(-4, 9, size=(matches, events)) / 2,
            rng.integers(0, 2, size=(players, teams)),
        )
