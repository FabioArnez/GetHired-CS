import random
from collections import Counter

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

EXAMPLE = [
    (0, ["main"]),
    (1, ["main", "load"]),
    (2, ["main", "load"]),
    (3, ["main", "train"]),
    (4, ["main"]),
    (5, ["main", "load"]),
]
EXAMPLE_EVENTS = [
    ("start", 0, "main"), ("start", 1, "load"),
    ("end", 3, "load"), ("start", 3, "train"),
    ("end", 4, "train"), ("start", 5, "load"),
    ("end", 5, "load"), ("end", 5, "main"),
]
RECURSION = [(0, ["f"]), (1, ["f", "f"]), (2, ["f", "f", "g"]), (4, ["f"])]
RECURSION_EVENTS = [
    ("start", 0, "f"), ("start", 1, "f"), ("start", 2, "g"),
    ("end", 4, "g"), ("end", 4, "f"), ("end", 4, "f"),
]


# ---------------------------------------------------------------- test-only references
def lcp(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return k


def ref_events(samples):
    """Independent copy of the Level 1 rule, so Level 2 tests do not depend on your Level 1."""
    out, prev = [], []
    for ts, stack in samples:
        k = lcp(prev, stack)
        out += [("end", ts, f) for f in reversed(prev[k:])]
        out += [("start", ts, f) for f in stack[k:]]
        prev = list(stack)
    if samples:
        out += [("end", samples[-1][0], f) for f in reversed(prev)]
    return out


def brute_times(samples):
    """Sample-and-hold: between sample i and i+1 the program is in stack_i."""
    times = {f: [0, 0] for _, stack in samples for f in stack}
    for (ts, stack), (nxt, _) in zip(samples, samples[1:]):
        for f in set(stack):
            times[f][0] += nxt - ts
        if stack:
            times[stack[-1]][1] += nxt - ts
    return {f: tuple(v) for f, v in times.items()}


def random_samples(rng, n, alphabet="abc"):
    """Random walk over stacks; a tiny alphabet makes recursion and repeated calls common."""
    samples, stack, ts = [], [], 0
    for _ in range(n):
        stack = stack[: rng.randint(0, len(stack))]
        stack += [rng.choice(alphabet) for _ in range(rng.randint(0, 3))]
        samples.append((ts, list(stack)))
        ts += rng.randint(1, 3)
    return samples


def check_replay(samples, events):
    """Replaying the events on a stack must reproduce every sampled stack, with LIFO ends."""
    sample_ts = [ts for ts, _ in samples]
    assert all(e[1] in sample_ts for e in events), f"event timestamps must be sample timestamps: {events}"
    assert [e[1] for e in events] == sorted(e[1] for e in events), f"events out of time order: {events}"
    stack, j = [], 0
    for i, (ts, want) in enumerate(samples):
        seen_want = stack == want
        while j < len(events) and events[j][1] == ts:
            kind, _, name = events[j]
            if kind == "start":
                stack.append(name)
            else:
                assert kind == "end", f"unknown event kind {kind!r}"
                assert stack and stack[-1] == name, (
                    f"{events[j]} does not close the innermost open call (stack {stack}); "
                    f"samples={samples}"
                )
                stack.pop()
            j += 1
            seen_want = seen_want or stack == want
        if i < len(samples) - 1:
            assert stack == want, f"after the events at t={ts} the stack is {stack}, sample says {want}; samples={samples}"
        else:
            assert seen_want, f"the last sample's stack {want} never appears; samples={samples}"
    assert stack == [], f"calls left open at the end: {stack}"
    starts = sum(e[0] == "start" for e in events)
    minimal = sum(len(s) - lcp(p, s) for p, s in zip([[]] + [s for _, s in samples], [s for _, s in samples]))
    assert starts == minimal, f"{starts} start events, expected {minimal} (a surviving call was restarted?)"


# ---------------------------------------------------------------- Level 1
def test_level1_example():
    got = m.samples_to_events(EXAMPLE)
    assert got == EXAMPLE_EVENTS, f"got {got}\nexpected {EXAMPLE_EVENTS}"


def test_level1_recursion_same_name_at_several_depths():
    got = m.samples_to_events(RECURSION)
    assert got == RECURSION_EVENTS, f"got {got}\nexpected {RECURSION_EVENTS}"


def test_level1_same_name_under_a_different_parent_is_a_new_call():
    samples = [(0, ["a", "b", "c"]), (1, ["a", "x", "c"])]
    want = [
        ("start", 0, "a"), ("start", 0, "b"), ("start", 0, "c"),
        ("end", 1, "c"), ("end", 1, "b"), ("start", 1, "x"), ("start", 1, "c"),
        ("end", 1, "c"), ("end", 1, "x"), ("end", 1, "a"),
    ]
    got = m.samples_to_events(samples)
    assert got == want, f"c's parent changed, so c is a new call.\ngot {got}\nexpected {want}"


def test_level1_idle_gap_splits_calls():
    samples = [(0, ["a"]), (1, []), (2, ["a"])]
    want = [("start", 0, "a"), ("end", 1, "a"), ("start", 2, "a"), ("end", 2, "a")]
    got = m.samples_to_events(samples)
    assert got == want, f"got {got}, expected {want}"


def test_level1_edge_cases():
    assert m.samples_to_events([]) == [], "no samples -> no events"
    assert m.samples_to_events([(3, [])]) == [], "an idle sample alone -> no events"
    got = m.samples_to_events([(7, ["a", "b"])])
    want = [("start", 7, "a"), ("start", 7, "b"), ("end", 7, "b"), ("end", 7, "a")]
    assert got == want, f"single sample: got {got}, expected {want}"
    got = m.samples_to_events([(0.5, ["a"]), (1.25, ["a"])])
    assert got == [("start", 0.5, "a"), ("end", 1.25, "a")], f"float timestamps: got {got}"


def test_level1_does_not_modify_the_input():
    samples = [(0, ["a", "b"]), (1, ["a"]), (2, ["a", "c"])]
    copy = [(ts, list(s)) for ts, s in samples]
    m.samples_to_events(samples)
    assert samples == copy, "samples_to_events must not modify its input"


def test_level1_rejects_backwards_timestamps():
    with pytest.raises(ValueError):
        m.samples_to_events([(0, ["a"]), (2, ["a"]), (1, ["a"])])


def test_level1_random_replay():
    rng = random.Random(1)
    for _ in range(300):
        samples = random_samples(rng, rng.randint(1, 12))
        check_replay(samples, m.samples_to_events(samples))


# ---------------------------------------------------------------- Level 2
def test_level2_example():
    got = m.function_times(EXAMPLE_EVENTS)
    want = {"main": (5, 2), "load": (2, 2), "train": (1, 1)}
    assert got == want, f"got {got}, expected {want}"


def test_level2_recursion_is_not_double_counted():
    got = m.function_times(RECURSION_EVENTS)
    want = {"f": (4, 2), "g": (2, 2)}
    assert got == want, f"got {got}, expected {want} (inner f runs inside outer f: total is 4, not 7)"


def test_level2_edge_cases():
    assert m.function_times([]) == {}, "no events -> {}"
    events = [("start", 0, "a"), ("start", 5, "b"), ("end", 5, "b"), ("end", 5, "a")]
    got = m.function_times(events)
    assert got == {"a": (5, 5), "b": (0, 0)}, f"a zero-length call still gets a key: got {got}"
    events = [("start", 0.0, "a"), ("start", 0.1, "b"), ("end", 0.3, "b"), ("end", 0.35, "a")]
    got = m.function_times(events)
    assert set(got) == {"a", "b"}, f"got {got}"
    assert got["a"] == pytest.approx((0.35, 0.15)), f"a: got {got['a']}, expected (0.35, 0.15)"
    assert got["b"] == pytest.approx((0.2, 0.2)), f"b: got {got['b']}, expected (0.2, 0.2)"


@pytest.mark.parametrize(
    "events",
    [
        [("start", 0, "a"), ("start", 1, "b"), ("end", 2, "a"), ("end", 3, "b")],  # not LIFO
        [("start", 0, "a")],  # never closed
        [("end", 0, "a")],  # nothing open
    ],
)
def test_level2_rejects_malformed_events(events):
    with pytest.raises(ValueError):
        m.function_times(events)


def test_level2_random_against_brute_force():
    rng = random.Random(2)
    for _ in range(300):
        samples = random_samples(rng, rng.randint(1, 12))
        got = m.function_times(ref_events(samples))
        want = brute_times(samples)
        assert got == want, f"samples={samples}\ngot {got}\nexpected {want}"


def test_level2_composes_with_level1():
    rng = random.Random(3)
    samples = random_samples(rng, 50, alphabet="abcd")
    got = m.function_times(m.samples_to_events(samples))
    assert got == brute_times(samples), f"samples={samples}"


# ---------------------------------------------------------------- Level 3
def test_level3_examples():
    got = m.folded_stacks(EXAMPLE)
    assert got == ["main 2", "main;load 3", "main;train 1"], f"got {got}"
    got = m.folded_stacks(RECURSION)
    assert got == ["f 2", "f;f 1", "f;f;g 1"], f"got {got}"


def test_level3_edge_cases():
    assert m.folded_stacks([]) == [], "no samples -> []"
    got = m.folded_stacks([(0, []), (1, ["a"]), (2, []), (3, ["a"])])
    assert got == ["a 2"], f"idle samples are skipped: got {got}"


def test_level3_random_against_counter():
    rng = random.Random(4)
    for _ in range(200):
        samples = random_samples(rng, rng.randint(0, 15))
        counts = Counter(";".join(s) for _, s in samples if s)
        want = sorted(f"{k} {v}" for k, v in counts.items())
        got = m.folded_stacks(samples)
        assert got == want, f"samples={samples}\ngot {got}\nexpected {want}"
