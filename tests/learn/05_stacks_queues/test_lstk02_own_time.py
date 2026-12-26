import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(log):
    """For each "end": walk back to its "start", then add up the time during which nothing nested was running."""
    out = []
    for j, (kind, name, _) in enumerate(log):
        if kind != "end":
            continue
        ends_passed = 0
        i = j - 1
        while log[i][0] == "end" or ends_passed > 0:
            ends_passed += 1 if log[i][0] == "end" else -1
            i -= 1
        own = 0
        depth = 0  # how many tasks are running, counted from this task (1 = this task is the innermost)
        for p in range(i, j):
            depth += 1 if log[p][0] == "start" else -1
            if depth == 1:
                own += log[p + 1][2] - log[p][2]
        out.append((name, own))
    return out


def check(log):
    got = m.own_times(list(log))
    want = brute(log)
    assert got == want, f"own_times({log}) returned {got!r}, expected {want!r}"


def random_log(rng, tasks):
    """A correct log with `tasks` tasks: random nesting, names that repeat, times that never decrease."""
    log = []
    open_names = []
    t = 0
    started = 0
    while started < tasks or open_names:
        t += rng.randint(0, 4)
        if started < tasks and (not open_names or rng.random() < 0.5):
            name = rng.choice("abc")
            open_names.append(name)
            log.append(("start", name, t))
            started += 1
        else:
            log.append(("end", open_names.pop(), t))
    return log


def test_examples():
    check([("start", "a", 0), ("start", "b", 2), ("end", "b", 5), ("end", "a", 9)])
    check([("start", "a", 0), ("start", "b", 1), ("start", "c", 2), ("end", "c", 4), ("end", "b", 7), ("end", "a", 8)])
    check([("start", "a", 0), ("start", "b", 1), ("end", "b", 2), ("start", "b", 4), ("end", "b", 7), ("end", "a", 10)])
    check([])


def test_tasks_side_by_side():
    check([("start", "a", 0), ("end", "a", 3)])
    check([("start", "a", 0), ("end", "a", 3), ("start", "b", 3), ("end", "b", 4), ("start", "c", 10), ("end", "c", 12)])


def test_only_directly_nested_tasks_are_taken_off():
    # c is inside b, and b is inside a: a loses b's whole duration once, and c is not taken off again
    check([("start", "a", 0), ("start", "b", 10), ("start", "c", 20), ("end", "c", 30), ("end", "b", 50), ("end", "a", 100)])
    # two tasks directly inside a: both are taken off
    check([("start", "a", 0), ("start", "b", 1), ("end", "b", 4), ("start", "c", 5), ("end", "c", 9), ("end", "a", 10)])


def test_a_task_inside_a_task_of_the_same_name():
    check([("start", "f", 0), ("start", "f", 2), ("start", "f", 3), ("end", "f", 4), ("end", "f", 8), ("end", "f", 9)])


def test_tasks_that_take_no_time():
    check([("start", "a", 5), ("end", "a", 5)])
    check([("start", "a", 0), ("start", "b", 0), ("end", "b", 6), ("end", "a", 6)])


def test_random_against_walking_back():
    rng = random.Random(21)
    for _ in range(300):
        check(random_log(rng, rng.randint(1, 7)))


def test_deep_and_long_logs_in_one_pass():
    depth = 50_000
    deep = [("start", "t", i) for i in range(depth)] + [("end", "t", depth + i) for i in range(depth)]
    flat = []
    for i in range(depth):
        flat.append(("start", "t", 3 * i))
        flat.append(("end", "t", 3 * i + 2))
    start = time.perf_counter()
    got_deep = m.own_times(deep)
    got_flat = m.own_times(flat)
    elapsed = time.perf_counter() - start
    # the innermost task runs for 1 unit; each task around it for 1 unit before and 1 unit after the task inside
    want_deep = [("t", 1)] + [("t", 2)] * (depth - 1)
    assert got_deep == want_deep, (
        f"{depth} tasks nested inside each other: expected own time 1 for the innermost and 2 for every other, "
        f"got a list that starts {got_deep[:3]!r}"
    )
    assert got_flat == [("t", 2)] * depth, f"{depth} tasks side by side, each 2 long: got a list that starts {got_flat[:3]!r}"
    assert elapsed < 1.5, f"own_times took {elapsed:.2f} s on two logs of {2 * depth} events; one pass takes well under a second"
