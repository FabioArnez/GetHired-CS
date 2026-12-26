"""pe09 · A Task Scheduler with Dependencies  (medium · 35 min)

Skills: topological sort, cycle reporting, ThreadPoolExecutor, event loop over futures, failure propagation    Similar: LeetCode 210
Why it matters: "run these jobs in dependency order, in parallel" is the core of pipeline orchestrators (Airflow DAGs,
Slurm `--dependency=afterok`, Makefiles, ML data/eval pipelines). Graph questions (topological sort) are reported as
a popular coding topic in Google DeepMind loops, and concurrency-flavoured practical-engineering rounds
(Google DeepMind, Anthropic-style live coding, CodeSignal-style assessments as used by Mistral) grow this kind of
task level by level. This exact task is illustrative, not a confirmed question.

Problem
-------
`tasks` is a dict `{name: (fn, deps)}`: `fn` is a zero-argument callable and `deps` a list of task names that must
finish successfully before `fn` may start. The spec grows in three levels (tests test_level<N>_...); run one level with:
    pytest <test file> -k level1

Level 1 - `topo_order(tasks) -> list[str]`
    * Return every task name once, such that each task appears after all its dependencies (any valid order is fine).
    * A dependency that is not a key of `tasks` -> raise `KeyError`.
    * If the graph has a cycle, raise `CycleError` (a `ValueError`, given below) whose attribute `.cycle` is a list of
      names `[c0, c1, ..., ck]` such that c0 depends on c1, c1 on c2, ..., and ck depends on c0. A self-dependency
      `a -> a` is the cycle `["a"]`. Report one cycle; it must be a real one, not just "some nodes are stuck".

Level 2 - `run_tasks(tasks, max_workers=4) -> RunResult` (RunResult is given below)
    * First check the graph exactly as Level 1 does (raise CycleError / KeyError before running anything).
    * Run the tasks on a `concurrent.futures.ThreadPoolExecutor(max_workers)`. Start each task the moment all its
      dependencies have finished, NOT level by level: a slow task must not delay an unrelated task that is ready.
    * `RunResult.results` maps each task name to the value its `fn` returned.

Level 3 - failures
    * If `fn` raises an `Exception`, record it in `RunResult.failed[name]`. Do not crash, do not retry.
    * Every task that depends on it, directly or transitively, is never started. It is reported in
      `RunResult.skipped[name] = root` where `root` is the name of a failed task it depends on (transitively). If
      several failed tasks qualify, use the alphabetically smallest name.
    * Tasks that do not depend on a failure still run and appear in `results` (a failing branch must not stop
      unrelated branches).

Examples
--------
    tasks = {"train": (train, ["data"]), "data": (load, []), "eval": (evaluate, ["train"]), "plot": (plot, ["data"])}
    topo_order(tasks)     ->  ["data", "train", "plot", "eval"]      # or any order with data first, train before eval
    topo_order({"a": (f, ["b"]), "b": (f, ["a"])})   raises CycleError with .cycle == ["a", "b"]  (rotation may differ)

    # if `train` raises ValueError("nan loss"):
    #   run_tasks(tasks) -> results={"data": ..., "plot": ...}, failed={"train": ValueError(..)}, skipped={"eval": "train"}

Constraints
-----------
Up to a few thousand tasks; task bodies are slow, I/O bound and thread-safe. Standard library only
(collections, concurrent.futures). No busy-waiting: block on futures, do not poll with sleep.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

# >>> HIDE
from collections import defaultdict, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

HINTS = [
    "Level 1: you need a DFS where a node is emitted after all its dependencies (post-order). Track three states per node: unvisited / on the current path / done.",
    "Reaching a node that is on the current path closes a cycle: slice the path list from that node. Use an explicit stack if you worry about long chains (recursion limit).",
    "Level 2: keep `remaining[name] = number of unfinished deps` and `dependents[name]`. Submit everything at 0. Then loop: `done, _ = wait(running, return_when=FIRST_COMPLETED)`; for each finished future decrement its dependents' counters and submit those that reach 0. Keep a dict future -> name.",
    "Level 3: use future.exception(). On failure do not decrement the dependents; BFS over the dependents graph and mark every descendant skipped with this root. Descendants never reach 0, so they are never submitted; the loop ends when nothing is running.",
]
# <<< HIDE


class CycleError(ValueError):
    """Raised when the dependency graph has a cycle; `.cycle` lists the names on it."""

    def __init__(self, cycle: list[str]):
        super().__init__("dependency cycle: " + " -> ".join(cycle + cycle[:1]))
        self.cycle = cycle


@dataclass
class RunResult:
    results: dict[str, Any] = field(default_factory=dict)  # name -> return value
    failed: dict[str, Exception] = field(default_factory=dict)  # name -> exception raised
    skipped: dict[str, str] = field(default_factory=dict)  # name -> root failed task


def topo_order(tasks: dict[str, tuple[Callable[[], Any], list[str]]]) -> list[str]:
    # >>> SOLUTION
    for name, (_, deps) in tasks.items():
        for d in deps:
            if d not in tasks:
                raise KeyError(f"task {name!r} depends on unknown task {d!r}")

    # Iterative DFS, post-order: a node is emitted after all its dependencies.
    # colour: absent = unvisited, 1 = on the current path, 2 = done.
    colour: dict[str, int] = {}
    order: list[str] = []
    for root in tasks:
        if root in colour:
            continue
        path = [root]
        colour[root] = 1
        stack = [iter(tasks[root][1])]
        while stack:
            for d in stack[-1]:
                if colour.get(d) == 1:  # back edge: d is on the path, so the path from d closes a cycle
                    raise CycleError(path[path.index(d):])
                if d not in colour:
                    colour[d] = 1
                    path.append(d)
                    stack.append(iter(tasks[d][1]))
                    break
            else:  # all deps of path[-1] explored
                node = path.pop()
                stack.pop()
                colour[node] = 2
                order.append(node)
    return order
    # <<< SOLUTION


def run_tasks(tasks: dict[str, tuple[Callable[[], Any], list[str]]], max_workers: int = 4) -> RunResult:
    # >>> SOLUTION
    topo_order(tasks)  # validates: KeyError / CycleError before anything runs

    dependents: dict[str, list[str]] = defaultdict(list)
    remaining = {}
    for name, (_, deps) in tasks.items():
        remaining[name] = len(set(deps))  # set(): a repeated dep counts once
        for d in set(deps):
            dependents[d].append(name)

    out = RunResult()
    roots: dict[str, set[str]] = defaultdict(set)  # skipped name -> failed ancestors

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        running = {pool.submit(tasks[n][0]): n for n, k in remaining.items() if k == 0}
        while running:
            done, _ = wait(running, return_when=FIRST_COMPLETED)  # blocks; no polling
            for fut in done:
                name = running.pop(fut)
                exc = fut.exception()
                if exc is None:
                    out.results[name] = fut.result()
                    for nxt in dependents[name]:
                        remaining[nxt] -= 1
                        if remaining[nxt] == 0:
                            running[pool.submit(tasks[nxt][0])] = nxt
                else:
                    out.failed[name] = exc  # type: ignore[assignment]
                    # Never decrement its dependents: they can never reach 0, hence never start.
                    queue, seen = deque([name]), {name}
                    while queue:
                        for nxt in dependents[queue.popleft()]:
                            if nxt not in seen:
                                seen.add(nxt)
                                roots[nxt].add(name)
                                queue.append(nxt)
    out.skipped = {n: min(r) for n, r in roots.items()}
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) for the order; the scheduler does O(1) work per edge, so O(V + E) plus the task bodies.
# Common bugs:
#   * Level-by-level execution (run layer 1, join, run layer 2): correct but slow; one straggler blocks everything.
#     The counters + wait(FIRST_COMPLETED) loop fixes it.
#   * Declaring a cycle when Kahn's algorithm gets stuck but returning all stuck nodes: many of them merely depend
#     on the cycle. Find a real cycle with DFS (or follow "one unmet dep" pointers from a stuck node until a repeat).
#   * Recursive DFS: fine for interviews, but hits the recursion limit on long chains (thousands of tasks).
#   * Dependencies listed twice (["a", "a"]) breaking the counters: count distinct deps.
#   * Submitting from inside worker threads and waiting there: deadlocks a small pool. Keep the scheduling in ONE
#     thread (the caller) and let workers only run `fn`.
#   * Skipping only direct dependents: the transitive ones would then wait forever or run without their inputs.
# Follow-ups interviewers ask:
#   * Pass dependency outputs into `fn`? Call `fn(**{d: results[d] for d in deps})` at submit time.
#   * Retries with backoff, per-task timeouts, cancellation (Future.cancel only works before start)?
#   * Threads vs processes: threads for I/O (GIL released); ProcessPoolExecutor needs picklable callables for CPU work.
#   * How does this map to Airflow / Slurm? Airflow trigger rules (all_success is our behaviour; all_done would run
#     dependents after failures), Slurm `afterok` vs `afterany`. Priority: run the critical path first.
#   * Cycle detection when the graph is edited incrementally: rerun the DFS from the changed nodes only.
# Related: pe07 (concurrent crawler), pe05 (bounded queue).
# <<< HIDE
