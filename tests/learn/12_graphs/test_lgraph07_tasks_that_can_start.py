import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

ADJ = {"dig": ["pour"], "order": ["pour", "build"], "pour": ["build"], "build": ["paint"], "paint": []}


def brute(adj, finished):
    """For every task, search all the lists for the tasks that point to it."""
    out = []
    for t in adj:
        if t in finished:
            continue
        if all(p in finished for p in adj if t in adj[p]):
            out.append(t)
    return sorted(out)


def check(adj, finished):
    got = m.can_start({t: list(nxts) for t, nxts in adj.items()}, set(finished))
    want = brute(adj, finished)
    assert got == want, f"can_start({adj}, {sorted(finished)}) returned {got!r}, expected {want!r}"


def test_examples():
    check(ADJ, set())
    check(ADJ, {"dig"})
    check(ADJ, {"dig", "order"})
    check(ADJ, {"dig", "order", "pour", "build", "paint"})


def test_a_finished_task_is_not_started_again():
    check(ADJ, {"order"})
    check({"a": ["b"], "b": []}, {"a", "b"})
    check({"a": [], "b": [], "c": []}, {"b"})


def test_waits_for_every_task_that_points_to_it():
    fan_in = {"a": ["d"], "b": ["d"], "c": ["d"], "d": []}
    check(fan_in, {"a", "b"})
    check(fan_in, {"a", "b", "c"})
    check(fan_in, {"c"})


def test_the_answer_is_sorted():
    check({"pear": [], "apple": [], "fig": ["kiwi"], "kiwi": []}, set())
    check({"z": ["m"], "m": [], "y": ["m"], "b": [], "a": ["b"]}, {"z", "y", "a"})


def test_no_tasks_and_tasks_without_arrows():
    check({}, set())
    check({"a": [], "b": []}, set())
    check({"a": [], "b": []}, {"a"})


def test_arrows_in_a_circle():
    # nothing on the circle can start; the task outside it can
    check({"a": ["b"], "b": ["c"], "c": ["a"], "d": ["a"]}, set())
    check({"a": ["b"], "b": ["c"], "c": ["a"], "d": ["a"]}, {"d"})


def test_random_against_search_per_task():
    rng = random.Random(4)
    for _ in range(300):
        n = rng.randint(1, 8)
        tasks = [chr(ord("a") + i) for i in range(n)]
        rng.shuffle(tasks)
        adj = {t: [] for t in tasks}
        for i in range(n):
            for j in range(i + 1, n):  # arrows only from an earlier task of the shuffled list to a later one
                if rng.random() < 0.3:
                    adj[tasks[i]].append(tasks[j])
        done = rng.randint(0, n)
        finished = set(tasks[:done]) if rng.random() < 0.7 else set(rng.sample(tasks, done))
        check(adj, finished)


def test_large_job_every_arrow_once():
    n = 30_000
    adj = {i: [j for j in (i + 3, i + 4) if j < n] for i in range(n)}
    finished = {i for i in range(n) if i % 7 < 3}
    if langs.compiled():  # a compiled answer takes only the type of the stub: strings of equal length, in the same order
        got = m.can_start({f"{i:05d}": [f"{j:05d}" for j in nxts] for i, nxts in adj.items()}, {f"{i:05d}" for i in finished})
        got = [int(t) for t in got]
    else:
        got = m.can_start(adj, finished)
    # task i waits for i - 3 and i - 4, as far as they exist
    want = [i for i in range(n) if i not in finished and all(p in finished for p in (i - 3, i - 4) if p >= 0)]
    assert len(want) > 8000, "the test itself is wrong: too few tasks can start"
    assert got == want, f"on a job of {n} tasks, expected {len(want)} tasks {want[:6]}..., got {str(got)[:60]}..."
