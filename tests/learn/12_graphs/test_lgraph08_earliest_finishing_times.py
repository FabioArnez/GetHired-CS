import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

DURATION = {"walls": 5, "roof": 3, "wires": 2, "paint": 1, "garden": 4}
BEFORE = [("walls", "roof"), ("walls", "wires"), ("roof", "paint"), ("wires", "paint")]


def slow(duration, before):
    """Reference without counts: push every start time along every pair until nothing changes. Without a circle
    that settles within as many rounds as there are tasks; with a circle the times grow for ever."""
    start = {t: 0 for t in duration}
    for _ in range(len(duration) + 1):
        changed = False
        for x, y in before:
            if start[x] + duration[x] > start[y]:
                start[y] = start[x] + duration[x]
                changed = True
        if not changed:
            return {t: start[t] + duration[t] for t in duration}
    return None


def check(duration, before):
    got = m.earliest_finish(dict(duration), list(before))
    want = slow(duration, before)
    assert got == want, f"earliest_finish({duration}, {before}) returned {got!r}, expected {want!r}"


def test_examples():
    check(DURATION, BEFORE)
    check({"a": 2, "b": 3}, [])
    check({"a": 2, "b": 3}, [("a", "b"), ("b", "a")])


def test_a_chain_adds_up():
    check({"a": 4}, [])
    check({"a": 4, "b": 1, "c": 6}, [("a", "b"), ("b", "c")])
    check({"a": 4, "b": 1, "c": 6}, [("c", "b"), ("b", "a")])


def test_the_task_that_frees_is_not_always_the_last_to_finish():
    # c waits for a (finished at 10) and for b (finished at 1)
    check({"a": 10, "b": 1, "c": 1}, [("a", "c"), ("b", "c")])
    check({"a": 1, "b": 10, "c": 1}, [("a", "c"), ("b", "c")])
    check({"b": 1, "a": 10, "c": 1}, [("b", "c"), ("a", "c")])
    # a short direct arrow and a long way round to the same task
    check({"s": 1, "x": 7, "y": 2, "t": 1}, [("s", "t"), ("s", "x"), ("x", "y"), ("y", "t")])


def test_circles_give_none():
    check({"a": 1, "b": 1, "c": 1}, [("a", "b"), ("b", "c"), ("c", "a")])
    # d and e are fine on their own, but the circle a -> b -> a makes the whole answer None
    check({"a": 1, "b": 2, "d": 3, "e": 4}, [("a", "b"), ("b", "a"), ("d", "e")])
    # a circle that is entered from outside, and a task behind it
    check({"s": 2, "a": 1, "b": 1, "z": 5}, [("s", "a"), ("a", "b"), ("b", "a"), ("b", "z")])


def test_random_against_slow_reference():
    rng = random.Random(8)
    for round_ in range(400):
        n = rng.randint(1, 7)
        tasks = [chr(ord("a") + i) for i in range(n)]
        rng.shuffle(tasks)
        duration = {t: rng.randint(1, 9) for t in tasks}
        pairs = [(tasks[i], tasks[j]) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.35]
        if round_ % 3 == 0 and n >= 2:  # one arrow backwards: it closes a circle if there is a way forwards
            i, j = sorted(rng.sample(range(n), 2))
            pairs.append((tasks[j], tasks[i]))
        rng.shuffle(pairs)
        check(duration, pairs)


def test_large_project_every_pair_once():
    n = 40_000
    name = str if langs.compiled() else int  # a compiled answer takes only the type of the stub
    duration = {name(i): 1 + i % 3 for i in range(n)}
    # one long chain 0 -> 1 -> 2 -> ..., and every task also waits for the task ten places back
    before = [(name(i), name(i + 1)) for i in range(n - 1)] + [(name(i), name(i + 10)) for i in range(n - 10)]
    got = m.earliest_finish(duration, before)
    want = {}
    total = 0
    for i in range(n):  # the chain is the slowest way to every task, so the finishing times are running totals
        total += duration[name(i)]
        want[name(i)] = total
    assert got == want, f"on a chain of {n} tasks the last one is finished at {total}; got {str(got)[:60]}..."
    before.append((name(n - 1), name(n - 5)))  # closes a circle
    got = m.earliest_finish(duration, before)
    assert got is None, f"the pair ({n - 1}, {n - 5}) closes a circle: expected None, got {str(got)[:60]}..."
