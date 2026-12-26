import math
import random
import statistics

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def stats_of(xs):
    s = m.RunningStats()
    for x in xs:
        s.push(x)
    return s


def noisy(n, offset, seed=0, scale=1.0):
    rng = random.Random(seed)
    return [offset + rng.gauss(0, scale) for _ in range(n)]


# ---------------------------------------------------------------- level 1
def test_level1_example():
    s = stats_of([2, 4, 4, 4, 5, 5, 7, 9])
    assert s.count == 8
    assert s.mean == pytest.approx(5.0)
    assert s.variance() == pytest.approx(4.0)
    assert s.std() == pytest.approx(2.0)
    assert s.variance(sample=True) == pytest.approx(32 / 7)
    assert s.std(sample=True) == pytest.approx(math.sqrt(32 / 7))


def test_level1_count_updates():
    s = m.RunningStats()
    assert s.count == 0
    s.push(1.0)
    s.push(2.0)
    assert s.count == 2


def test_level1_empty_and_single():
    s = m.RunningStats()
    with pytest.raises(ValueError):
        s.mean
    with pytest.raises(ValueError):
        s.variance()
    s.push(3.5)
    assert s.mean == 3.5
    assert s.variance() == 0.0
    with pytest.raises(ValueError):
        s.variance(sample=True)


def test_level1_matches_statistics_module():
    xs = noisy(3000, 0.0, seed=1, scale=5.0)
    s = stats_of(xs)
    assert s.mean == pytest.approx(statistics.fmean(xs), abs=1e-9)
    assert s.variance() == pytest.approx(statistics.pvariance(xs), rel=1e-9)
    assert s.variance(sample=True) == pytest.approx(statistics.variance(xs), rel=1e-9)
    assert s.std() == pytest.approx(statistics.pstdev(xs), rel=1e-9)


def test_level1_large_offset_is_stable():
    # E[x^2] - E[x]^2 gives garbage (even negative values) here.
    xs = noisy(4000, 1e9, seed=2)
    s = stats_of(xs)
    want = statistics.pvariance(xs)
    assert s.variance() == pytest.approx(want, rel=1e-6), f"got {s.variance()}, expected {want}"
    assert s.variance(sample=True) == pytest.approx(statistics.variance(xs), rel=1e-6)
    assert s.mean == pytest.approx(statistics.fmean(xs), rel=1e-12)


def test_level1_constant_stream_has_zero_variance():
    s = stats_of([1e9 + 0.1] * 1000)
    assert s.variance() == pytest.approx(0.0, abs=1e-6)
    assert s.variance() >= 0.0


def test_level1_does_not_store_observations():
    s = stats_of(range(2000))
    stored = [v for v in vars(s).values() if isinstance(v, (list, tuple, set, dict))]
    assert not stored, "RunningStats must use O(1) memory"


# ---------------------------------------------------------------- level 2
def test_level2_merge_equals_single_pass():
    xs = noisy(2000, 0.0, seed=3, scale=3.0)
    for cut in (1, 500, 1999):
        a, b = stats_of(xs[:cut]), stats_of(xs[cut:])
        c = a.merge(b)
        full = stats_of(xs)
        assert c.count == 2000
        assert c.mean == pytest.approx(full.mean, abs=1e-9)
        assert c.variance() == pytest.approx(full.variance(), rel=1e-9)
        assert c.variance(sample=True) == pytest.approx(full.variance(sample=True), rel=1e-9)


def test_level2_merge_large_offset_and_shifted_shards():
    xs = noisy(1500, 1e9, seed=4)
    ys = noisy(2500, 1e9 + 7, seed=5, scale=2.0)
    c = stats_of(xs).merge(stats_of(ys))
    want = statistics.pvariance(xs + ys)
    assert c.variance() == pytest.approx(want, rel=1e-6)
    assert c.mean == pytest.approx(statistics.fmean(xs + ys), rel=1e-12)


def test_level2_merge_empty_operands():
    xs = [1.0, 2.0, 6.0]
    full = stats_of(xs)
    for c in (stats_of(xs).merge(m.RunningStats()), m.RunningStats().merge(stats_of(xs))):
        assert c.count == 3
        assert c.mean == pytest.approx(full.mean)
        assert c.variance() == pytest.approx(full.variance())
    both = m.RunningStats().merge(m.RunningStats())
    assert both.count == 0


def test_level2_merge_returns_new_object_and_leaves_operands():
    a, b = stats_of([1.0, 2.0, 3.0]), stats_of([10.0, 20.0])
    c = a.merge(b)
    assert c is not a and c is not b
    assert (a.count, a.mean) == (3, pytest.approx(2.0))
    assert (b.count, b.mean) == (2, pytest.approx(15.0))
    c.push(100.0)
    assert a.count == 3 and b.count == 2
    empty_merge = m.RunningStats().merge(a)
    empty_merge.push(5.0)
    assert a.count == 3, "merging with an empty stats must not alias the other operand"


def test_level2_tree_reduction_of_shards():
    xs = noisy(1600, 50.0, seed=6, scale=4.0)
    shards = [stats_of(xs[i:i + 100]) for i in range(0, 1600, 100)]
    while len(shards) > 1:
        shards = [shards[i].merge(shards[i + 1]) for i in range(0, len(shards), 2)]
    assert shards[0].variance() == pytest.approx(statistics.pvariance(xs), rel=1e-9)


def test_level2_merged_can_keep_pushing():
    xs = noisy(300, 0.0, seed=7)
    ys = noisy(300, 5.0, seed=8)
    c = stats_of(xs).merge(stats_of(ys))
    c.push(42.0)
    want = statistics.pvariance(xs + ys + [42.0])
    assert c.variance() == pytest.approx(want, rel=1e-9)


# ---------------------------------------------------------------- level 3
def test_level3_small_streams():
    rng = random.Random(0)
    assert m.reservoir_sample([], 3, rng) == []
    assert sorted(m.reservoir_sample([1, 2], 5, rng)) == [1, 2]
    assert sorted(m.reservoir_sample(range(4), 4, rng)) == [0, 1, 2, 3]
    assert m.reservoir_sample(range(10), 0, rng) == []
    with pytest.raises(ValueError):
        m.reservoir_sample(range(10), -1, rng)


def test_level3_size_distinct_and_membership():
    rng = random.Random(1)
    for _ in range(50):
        out = m.reservoir_sample(range(100), 7, rng)
        assert len(out) == 7 and len(set(out)) == 7 and set(out) <= set(range(100))


def test_level3_accepts_a_one_shot_generator():
    rng = random.Random(2)
    out = m.reservoir_sample((i * i for i in range(50)), 5, rng)
    assert len(out) == 5 and all(int(math.sqrt(v)) ** 2 == v for v in out)


def test_level3_each_item_included_with_probability_k_over_n():
    n, k, trials = 10, 3, 20000
    rng = random.Random(123)
    hits = [0] * n
    for _ in range(trials):
        for v in m.reservoir_sample(range(n), k, rng):
            hits[v] += 1
    expected = trials * k / n  # 6000, std ~ 65
    for v, h in enumerate(hits):
        assert abs(h - expected) < 400, f"item {v} chosen {h} times, expected about {expected:.0f}"


def test_level3_all_subsets_equally_likely():
    n, k, trials = 5, 2, 20000
    rng = random.Random(7)
    counts: dict = {}
    for _ in range(trials):
        key = tuple(sorted(m.reservoir_sample(range(n), k, rng)))
        counts[key] = counts.get(key, 0) + 1
    assert len(counts) == 10, "some subsets never appear"
    for key, c in counts.items():
        assert abs(c - 2000) < 250, f"subset {key} appeared {c} times, expected about 2000"


def test_level3_late_items_are_reachable_with_long_stream():
    # n much larger than k: the last items must still get in with probability k/n.
    n, k, trials = 50, 5, 6000
    rng = random.Random(11)
    last_half = 0
    for _ in range(trials):
        last_half += sum(v >= 25 for v in m.reservoir_sample(range(n), k, rng))
    assert abs(last_half / (trials * k) - 0.5) < 0.03


# ---------------------------------------------------------------- level 4
def test_level4_example_and_empty():
    r = m.RunningMedian()
    with pytest.raises(ValueError):
        r.median()
    for v in (5, 1, 3):
        r.add(v)
    assert r.median() == 3
    r.add(10)
    assert r.median() == 4.0


def test_level4_single_and_duplicates_and_negatives():
    r = m.RunningMedian()
    r.add(-2)
    assert r.median() == -2
    r.add(-2)
    assert r.median() == -2
    r.add(7)
    assert r.median() == -2
    r.add(7)
    assert r.median() == 2.5


def test_level4_matches_statistics_after_every_add():
    rng = random.Random(5)
    r = m.RunningMedian()
    seen = []
    for _ in range(600):
        x = rng.choice([rng.randint(-20, 20), rng.random() * 100 - 50])
        r.add(x)
        seen.append(x)
        assert r.median() == pytest.approx(statistics.median(seen)), f"after {len(seen)} adds"


def test_level4_monotone_inputs():
    r = m.RunningMedian()
    for i in range(1, 201):
        r.add(i)
        assert r.median() == pytest.approx((i + 1) / 2)
    r = m.RunningMedian()
    for i in range(200, 0, -1):
        r.add(i)
    assert r.median() == pytest.approx(100.5)


def test_level4_is_fast_for_many_adds():
    r = m.RunningMedian()
    rng = random.Random(0)
    for _ in range(50_000):
        r.add(rng.random())
    assert 0.45 < r.median() < 0.55
