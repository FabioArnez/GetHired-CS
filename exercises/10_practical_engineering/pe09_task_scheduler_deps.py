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
    # TODO: your code here
    raise NotImplementedError


def run_tasks(tasks: dict[str, tuple[Callable[[], Any], list[str]]], max_workers: int = 4) -> RunResult:
    # TODO: your code here
    raise NotImplementedError
