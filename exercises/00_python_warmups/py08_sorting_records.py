"""py08 · Sorting Records with Keys  (easy · 10 min)

Skills: dataclasses, sorted(key=...), tuple keys, stability, list.sort, f-strings   Similar: SQL ORDER BY
Why it matters: ranking results (leaderboards, beam candidates, experiment tables) is everyday
research-engineering code, and "sort by A descending, then B ascending" is a frequent sub-step
in coding rounds. Knowing that Python's sort is stable lets you build any multi-key order.

Problem
-------
`Run` (given below) is a dataclass with fields name: str, score: float, steps: int.

  * rank_runs(runs: list[Run]) -> list[Run]
      A NEW list ordered by score descending; equal scores by name ascending. Runs equal on
      both keys keep their input order. Do not modify `runs`.
  * sort_by_name_desc_score_asc(runs: list[Run]) -> list[Run]
      A NEW list ordered by name descending (Z to A); equal names by score ascending. Runs equal
      on both keys keep their input order. Do not modify `runs`.
  * sort_in_place_by_steps(runs: list[Run]) -> None
      Sort the given list itself by steps ascending and return None. Runs with equal steps keep
      their original relative order.
  * leaderboard(runs: list[Run], k: int) -> list[str]
      The first k runs in rank_runs order, formatted "<rank>. <name> <score with 3 decimals>",
      ranks starting at 1, e.g. "1. vit-b 0.931".

Examples
--------
    runs = [Run("cnn", 0.875, 300), Run("vit", 0.9, 100), Run("mlp", 0.875, 100)]
    [r.name for r in rank_runs(runs)]                    ->  ['vit', 'cnn', 'mlp']
    [r.name for r in sort_by_name_desc_score_asc(runs)]  ->  ['vit', 'mlp', 'cnn']
    sort_in_place_by_steps(runs); [r.name for r in runs] ->  ['vit', 'mlp', 'cnn']
    leaderboard(runs, 2)                                 ->  ['1. vit 0.900', '2. cnn 0.875']

Constraints
-----------
0 <= len(runs) <= 10^5.

Aim for
-------
One sorted(...) call per function where possible, O(n log n).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Run:
    name: str
    score: float
    steps: int


def rank_runs(runs: list[Run]) -> list[Run]:
    # TODO: your code here
    raise NotImplementedError


def sort_by_name_desc_score_asc(runs: list[Run]) -> list[Run]:
    # TODO: your code here
    raise NotImplementedError


def sort_in_place_by_steps(runs: list[Run]) -> None:
    # TODO: your code here
    raise NotImplementedError


def leaderboard(runs: list[Run], k: int) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
