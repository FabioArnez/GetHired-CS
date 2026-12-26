"""py02 · Group Records by Key  (easy · 10 min)

Skills: collections.defaultdict(list), dict comprehensions, deterministic output   Similar: SQL GROUP BY
Why it matters: "group these by X, then aggregate" is the backbone of evaluation scripts (mean
accuracy per model over seeds), log analysis and many hashing problems (alg04 groups anagrams
exactly this way). defaultdict removes the "if key not in d" boilerplate.

Problem
-------
A record is a dict such as {"model": "vit", "seed": 0, "acc": 0.93}. Every record has the keys
you are asked about, and the group values are mutually comparable (all str, or all int).

  * group_by(records: list[dict], key: str) -> dict
      Map each distinct value of record[key] to the list of records that have it, keeping the
      input order inside each list. The returned dict's keys must come out in sorted order, and
      it must be a plain dict (not a defaultdict), so a missing key raises KeyError.
  * invert(mapping: dict[str, str]) -> dict[str, list[str]]
      Invert a many-to-one mapping: each value maps to the sorted list of keys that point to it.
      Keys of the result in sorted order; plain dict.
  * mean_by(records: list[dict], key: str, field: str) -> list[tuple]
      One (group, count, mean of record[field]) tuple per distinct record[key], sorted by group.

Examples
--------
    runs = [{"model": "vit", "seed": 0, "acc": 0.9},
            {"model": "cnn", "seed": 0, "acc": 0.8},
            {"model": "vit", "seed": 1, "acc": 0.7}]
    group_by(runs, "model")         ->  {"cnn": [runs[1]], "vit": [runs[0], runs[2]]}
    group_by(runs, "seed")          ->  {0: [runs[0], runs[1]], 1: [runs[2]]}
    invert({"ana": "paris", "bo": "rome", "cy": "paris"})
                                    ->  {"paris": ["ana", "cy"], "rome": ["bo"]}
    mean_by(runs, "model", "acc")   ->  [("cnn", 1, 0.8), ("vit", 2, 0.8)]   (floats up to rounding)

Constraints
-----------
0 <= number of records <= 10^5.

Aim for
-------
One pass to group (O(n)), then O(g log g) to sort the g groups. No "if key in d" checks.
"""

from __future__ import annotations

from collections import defaultdict


def group_by(records: list[dict], key: str) -> dict:
    # TODO: your code here
    raise NotImplementedError


def invert(mapping: dict[str, str]) -> dict[str, list[str]]:
    # TODO: your code here
    raise NotImplementedError


def mean_by(records: list[dict], key: str, field: str) -> list[tuple]:
    # TODO: your code here
    raise NotImplementedError
