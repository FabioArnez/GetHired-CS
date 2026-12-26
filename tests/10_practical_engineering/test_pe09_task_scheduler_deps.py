import random
import threading
import time

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def noop():
    return None


def graph(spec):
    """{name: [deps]} -> tasks dict with noop bodies."""
    return {n: (noop, list(d)) for n, d in spec.items()}


def check_order(order, spec):
    assert sorted(order) == sorted(spec), f"order {order} must contain each of {sorted(spec)} exactly once"
    pos = {n: i for i, n in enumerate(order)}
    for n, deps in spec.items():
        for d in deps:
            assert pos[d] < pos[n], f"{n!r} must come after its dependency {d!r}, got order {order}"


def random_dag(rng, n):
    names = [f"t{i}" for i in range(n)]
    rng.shuffle(names)
    return {names[i]: [names[j] for j in range(i) if rng.random() < 0.2] for i in range(n)}


def check_cycle(err, spec):
    c = err.cycle
    assert isinstance(c, list) and c, f"CycleError.cycle must be a non-empty list, got {c!r}"
    for i, n in enumerate(c):
        nxt = c[(i + 1) % len(c)]
        assert nxt in spec[n], f"{n!r} does not depend on {nxt!r}, so {c} is not a cycle"


# ---------------------------------------------------------------- level 1

def test_level1_examples():
    spec = {"train": ["data"], "data": [], "eval": ["train"], "plot": ["data"]}
    check_order(m.topo_order(graph(spec)), spec)


def test_level1_empty_and_single():
    assert m.topo_order({}) == []
    assert m.topo_order(graph({"a": []})) == ["a"]


def test_level1_random_dags():
    rng = random.Random(1)
    for _ in range(100):
        spec = random_dag(rng, rng.randint(1, 15))
        check_order(m.topo_order(graph(spec)), spec)


def test_level1_diamond_and_duplicate_deps():
    spec = {"d": ["b", "c", "b"], "b": ["a"], "c": ["a"], "a": []}
    check_order(m.topo_order(graph(spec)), spec)


def test_level1_unknown_dependency():
    with pytest.raises(KeyError):
        m.topo_order(graph({"a": ["ghost"]}))


def test_level1_self_cycle():
    spec = {"a": ["a"], "b": []}
    with pytest.raises(m.CycleError) as ei:
        m.topo_order(graph(spec))
    assert ei.value.cycle == ["a"]


def test_level1_two_cycle_is_a_value_error():
    spec = {"a": ["b"], "b": ["a"]}
    with pytest.raises(ValueError) as ei:
        m.topo_order(graph(spec))
    assert isinstance(ei.value, m.CycleError)
    assert sorted(ei.value.cycle) == ["a", "b"]
    check_cycle(ei.value, spec)


def test_level1_cycle_excludes_tasks_that_merely_depend_on_it():
    # x and y hang off the cycle b -> c -> d -> b but are not on it; e is unrelated.
    spec = {"x": ["b"], "y": ["x"], "b": ["c"], "c": ["d"], "d": ["b", "e"], "e": []}
    with pytest.raises(m.CycleError) as ei:
        m.topo_order(graph(spec))
    assert sorted(ei.value.cycle) == ["b", "c", "d"], f"got {ei.value.cycle}"
    check_cycle(ei.value, spec)


def test_level1_cycle_random_against_construction():
    rng = random.Random(2)
    for _ in range(60):
        spec = random_dag(rng, rng.randint(3, 12))
        names = list(spec)
        k = rng.randint(2, 4)
        ring = [f"r{i}" for i in range(k)]
        for i, r in enumerate(ring):
            spec[r] = [ring[(i + 1) % k]] + rng.sample(names, 2)
        with pytest.raises(m.CycleError) as ei:
            m.topo_order(graph(spec))
        assert sorted(ei.value.cycle) == sorted(ring)
        check_cycle(ei.value, spec)


def test_level1_long_chain_no_recursion_limit():
    n = 5000
    spec = {f"t{i}": ([f"t{i - 1}"] if i else []) for i in range(n)}
    check_order(m.topo_order(graph(spec)), spec)


# ---------------------------------------------------------------- level 2

def test_level2_results_by_name_and_order_respected():
    log, lock = [], threading.Lock()

    def make(name):
        def fn():
            with lock:
                log.append(name)
            return name.upper()
        return fn

    spec = {"data": [], "train": ["data"], "eval": ["train"], "plot": ["data"]}
    tasks = {n: (make(n), d) for n, d in spec.items()}
    r = m.run_tasks(tasks, max_workers=3)
    assert r.results == {"data": "DATA", "train": "TRAIN", "eval": "EVAL", "plot": "PLOT"}
    assert sorted(log) == sorted(spec), "each task must run exactly once"
    check_order(log, spec)
    assert r.failed == {} and r.skipped == {}


def test_level2_empty():
    r = m.run_tasks({})
    assert r.results == {} and r.failed == {} and r.skipped == {}


def test_level2_random_dags_respect_dependencies():
    rng = random.Random(3)
    for _ in range(20):
        spec = random_dag(rng, rng.randint(1, 15))
        log, lock = [], threading.Lock()

        def make(name):
            def fn():
                with lock:
                    log.append(name)
                return name
            return fn

        r = m.run_tasks({n: (make(n), d) for n, d in spec.items()}, max_workers=4)
        assert r.results == {n: n for n in spec}
        check_order(log, spec)


def test_level2_cycle_raises_before_running_anything():
    ran = []
    tasks = {"a": (lambda: ran.append("a"), []), "b": (lambda: ran.append("b"), ["c"]), "c": (lambda: 1, ["b"])}
    with pytest.raises(m.CycleError):
        m.run_tasks(tasks)
    assert ran == [], "nothing may run when the graph has a cycle"
    with pytest.raises(KeyError):
        m.run_tasks({"a": (noop, ["zzz"])})


def test_level2_independent_tasks_really_run_concurrently():
    # Three independent tasks meet at a barrier: only possible if all run at the same time.
    barrier = threading.Barrier(3, timeout=3)

    def fn():
        barrier.wait()
        return "ok"

    r = m.run_tasks({n: (fn, []) for n in "abc"}, max_workers=3)
    assert r.results == {"a": "ok", "b": "ok", "c": "ok"}, "independent tasks must overlap in time"


def test_level2_dependents_of_a_fast_task_do_not_wait_for_a_slow_sibling():
    # No level-by-level barrier: `slow` (level 0) only finishes after `child` (level 1, child of `fast`) has started.
    child_started = threading.Event()

    def slow():
        return child_started.wait(timeout=3)

    def child():
        child_started.set()
        return "c"

    tasks = {"slow": (slow, []), "fast": (noop, []), "child": (child, ["fast"])}
    r = m.run_tasks(tasks, max_workers=3)
    assert r.results["slow"] is True, "child must start while slow is still running (schedule as soon as ready)"
    assert r.results["child"] == "c"


def test_level2_respects_max_workers():
    lock = threading.Lock()
    state = {"now": 0, "peak": 0}

    def fn():
        with lock:
            state["now"] += 1
            state["peak"] = max(state["peak"], state["now"])
        time.sleep(0.02)
        with lock:
            state["now"] -= 1

    m.run_tasks({f"t{i}": (fn, []) for i in range(8)}, max_workers=2)
    assert state["peak"] <= 2, f"used {state['peak']} concurrent tasks with max_workers=2"
    assert state["peak"] == 2, "should use both workers"


def test_level2_wide_graph_is_fast():
    n = 200
    tasks = {"root": (noop, [])}
    tasks.update({f"m{i}": (noop, ["root"]) for i in range(n)})
    tasks["sink"] = (lambda: "done", [f"m{i}" for i in range(n)])
    t0 = time.perf_counter()
    r = m.run_tasks(tasks, max_workers=8)
    assert r.results["sink"] == "done" and len(r.results) == n + 2
    assert time.perf_counter() - t0 < 1.5, "scheduler overhead too high (busy-wait or quadratic work?)"


# ---------------------------------------------------------------- level 3

def boom(msg="x"):
    def fn():
        raise ValueError(msg)
    return fn


def test_level3_example_from_statement():
    ran = []
    tasks = {
        "data": (lambda: ran.append("data") or 1, []),
        "train": (boom("nan loss"), ["data"]),
        "eval": (lambda: ran.append("eval"), ["train"]),
        "plot": (lambda: ran.append("plot") or 2, ["data"]),
    }
    r = m.run_tasks(tasks)
    assert r.results == {"data": 1, "plot": 2}
    assert list(r.failed) == ["train"] and isinstance(r.failed["train"], ValueError)
    assert str(r.failed["train"]) == "nan loss"
    assert r.skipped == {"eval": "train"}
    assert "eval" not in ran, "a dependent of a failed task must never start"


def test_level3_transitive_skip_reports_root_cause():
    ran = []
    tasks = {
        "a": (boom(), []),
        "b": (lambda: ran.append("b"), ["a"]),
        "c": (lambda: ran.append("c"), ["b"]),
        "d": (lambda: ran.append("d"), ["c", "z"]),
        "z": (lambda: "z", []),
    }
    r = m.run_tasks(tasks, max_workers=2)
    assert r.skipped == {"b": "a", "c": "a", "d": "a"}, f"skipped = {r.skipped}"
    assert ran == []
    assert r.results == {"z": "z"} and set(r.failed) == {"a"}


def test_level3_independent_branches_still_run():
    tasks = {"bad": (boom(), [])}
    tasks.update({f"ok{i}": (lambda i=i: i, []) for i in range(5)})
    tasks["after_ok"] = (lambda: "fine", ["ok0", "ok1"])
    tasks["after_bad"] = (lambda: "never", ["bad"])
    r = m.run_tasks(tasks, max_workers=3)
    assert r.results == {"ok0": 0, "ok1": 1, "ok2": 2, "ok3": 3, "ok4": 4, "after_ok": "fine"}
    assert r.skipped == {"after_bad": "bad"}


def test_level3_failure_while_a_sibling_is_still_running():
    # slow is still running when `bad` fails: its own dependents must still run afterwards.
    gate = threading.Event()

    def slow():
        gate.wait(timeout=3)
        return "slow"

    def bad():
        try:
            raise KeyError("k")
        finally:
            gate.set()

    tasks = {
        "slow": (slow, []),
        "bad": (bad, []),
        "after_slow": (lambda: "as", ["slow"]),
        "after_bad": (lambda: "ab", ["bad"]),
        "join": (lambda: "j", ["after_slow", "after_bad"]),
    }
    r = m.run_tasks(tasks, max_workers=2)
    assert r.results == {"slow": "slow", "after_slow": "as"}
    assert r.skipped == {"after_bad": "bad", "join": "bad"}
    assert isinstance(r.failed["bad"], KeyError)


def test_level3_two_failures_alphabetically_smallest_root():
    tasks = {
        "y": (boom(), []),
        "x": (boom(), []),
        "join": (noop, ["y", "x"]),
    }
    r = m.run_tasks(tasks, max_workers=1)
    assert set(r.failed) == {"x", "y"}
    assert r.skipped == {"join": "x"}


def test_level3_root_is_a_failed_task_not_an_intermediate_skipped_one():
    tasks = {
        "b": (boom(), []),
        "a": (boom(), []),
        "c": (noop, ["a"]),
        "d": (noop, ["c", "b"]),
    }
    r = m.run_tasks(tasks, max_workers=2)
    assert r.skipped == {"c": "a", "d": "a"}


def _ancestors(spec, n):
    out, stack = set(), list(spec[n])
    while stack:
        x = stack.pop()
        if x not in out:
            out.add(x)
            stack.extend(spec[x])
    return out


def test_level3_all_tasks_accounted_for_random():
    rng = random.Random(4)
    for _ in range(30):
        spec = random_dag(rng, rng.randint(1, 15))
        bad = {n for n in spec if rng.random() < 0.2}
        tasks = {n: (boom() if n in bad else (lambda n=n: n), d) for n, d in spec.items()}
        r = m.run_tasks(tasks, max_workers=3)
        skipped = {n for n in spec if _ancestors(spec, n) & bad}
        assert set(r.skipped) == skipped
        assert set(r.failed) == bad - skipped
        assert set(r.results) == set(spec) - bad - skipped
        for n, root in r.skipped.items():
            assert root in r.failed and root in _ancestors(spec, n)
            assert root == min(_ancestors(spec, n) & (bad - skipped))


def test_level2_duplicate_dependency_entries():
    tasks = {"a": (lambda: 1, []), "b": (lambda: 2, ["a", "a"])}
    r = m.run_tasks(tasks, max_workers=2)
    assert r.results == {"a": 1, "b": 2}, "a dependency listed twice must not block the task forever"
