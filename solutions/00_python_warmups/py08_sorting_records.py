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


# >>> HIDE
HINTS = [
    "sorted(runs, key=lambda r: (-r.score, r.name)): negate the numeric key to flip its direction.",
    "You cannot negate a string. Either sort twice (secondary key first, then the primary key with "
    "reverse=True: the sort is stable), or use reverse=True on (r.name, -r.score).",
    "list.sort() sorts in place and returns None; sorted() returns a new list. "
    "leaderboard: enumerate(..., start=1) and f'{i}. {r.name} {r.score:.3f}'.",
]
# <<< HIDE


def rank_runs(runs: list[Run]) -> list[Run]:
    # >>> SOLUTION
    return sorted(runs, key=lambda r: (-r.score, r.name))
    # <<< SOLUTION


def sort_by_name_desc_score_asc(runs: list[Run]) -> list[Run]:
    # >>> SOLUTION
    # Two stable passes: sort by the SECONDARY key first, then by the primary key.
    # Items equal on the primary key keep the order established by the first pass.
    by_score = sorted(runs, key=lambda r: r.score)
    return sorted(by_score, key=lambda r: r.name, reverse=True)  # reverse=True is still stable
    # <<< SOLUTION


def sort_in_place_by_steps(runs: list[Run]) -> None:
    # >>> SOLUTION
    runs.sort(key=lambda r: r.steps)  # mutates the caller's list; returns None by design
    # <<< SOLUTION


def leaderboard(runs: list[Run], k: int) -> list[str]:
    # >>> SOLUTION
    return [f"{i}. {r.name} {r.score:.3f}" for i, r in enumerate(rank_runs(runs)[:k], start=1)]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) comparisons (Timsort; O(n) on already-sorted or reverse-sorted runs).
# Stability: Python's sort never reorders items whose keys compare equal. So a multi-key
#   order = several sorts from the least to the most significant key. reverse=True keeps
#   stability (equal items are NOT reversed).
# One-sort alternative for name desc / score asc: sorted(runs, key=lambda r: (r.name, -r.score),
#   reverse=True). reverse flips both keys, so negate the one you want ascending.
# Other tools: operator.attrgetter("score", "name") is a fast key for ascending orders;
#   functools.cmp_to_key(cmp) for truly custom comparisons (e.g. "largest number" puzzles);
#   @dataclass(order=True) makes instances comparable field by field, in field order.
# Pitfalls:
#   * x = runs.sort() sets x to None. Classic.
#   * sorted() returns a new list, but the Run objects inside are the same objects (shallow).
#   * Float keys: NaN breaks sorting silently (every comparison with NaN is False).
#   * f"{0.9:.3f}" == "0.900": format specs round; do not round with round() then print.
# Follow-ups: top k without sorting everything (heapq.nsmallest with the same key, py05);
#   rank with ties sharing a rank ("dense rank": 1, 2, 2, 3).
# <<< HIDE
