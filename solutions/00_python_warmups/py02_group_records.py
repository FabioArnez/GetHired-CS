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

# >>> HIDE
HINTS = [
    "groups = defaultdict(list); groups[rec[key]].append(rec) never raises KeyError: a missing "
    "key starts as an empty list.",
    "A dict comprehension over sorted(groups) gives a plain dict with sorted keys: "
    "{k: groups[k] for k in sorted(groups)}.",
    "mean_by: reuse group_by, then build (k, len(rs), sum(r[field] for r in rs) / len(rs)).",
]
# <<< HIDE


def group_by(records: list[dict], key: str) -> dict:
    # >>> SOLUTION
    groups: defaultdict = defaultdict(list)
    for rec in records:
        groups[rec[key]].append(rec)  # a new key starts as [] automatically
    # Rebuild as a plain dict with sorted keys: deterministic output, and no silent
    # "missing key -> []" behaviour leaking to the caller.
    return {k: groups[k] for k in sorted(groups)}
    # <<< SOLUTION


def invert(mapping: dict[str, str]) -> dict[str, list[str]]:
    # >>> SOLUTION
    inv: defaultdict = defaultdict(list)
    for k, v in mapping.items():
        inv[v].append(k)
    return {v: sorted(ks) for v, ks in sorted(inv.items())}
    # <<< SOLUTION


def mean_by(records: list[dict], key: str, field: str) -> list[tuple]:
    # >>> SOLUTION
    return [
        (k, len(rs), sum(r[field] for r in rs) / len(rs))  # groups are never empty: no division by 0
        for k, rs in group_by(records, key).items()
    ]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) to group, O(g log g) to sort g groups (+ O(s log s) per inverted list).
# Why return a plain dict? A defaultdict silently inserts [] on every missing-key lookup
#   (even a read like d["typo"]), which hides bugs downstream. dict(groups) or a comprehension
#   converts it. Also: `key in d` on a defaultdict does NOT insert; `d[key]` does.
# Deterministic output matters in tests, logs and diffs: dicts keep insertion order (3.7+),
#   so inserting keys in sorted order gives sorted iteration.
# Alternatives: d.setdefault(k, []).append(x) (no import, slightly slower, allocates a list
#   every call); itertools.groupby(sorted(records, key=...), key=...) (O(n log n), and
#   groupby only merges ADJACENT equal keys, so you must sort first).
# Floating point: sum/len is fine here; for long float sums math.fsum is exact-rounded, and
#   statistics.fmean is a fast mean.
# Follow-ups:
#   * Mean AND standard deviation in one pass? Welford's algorithm (numerically stable).
#   * Records do not fit in memory? Stream them and keep (count, sum, sum_sq) per group.
# Related: alg04 (group anagrams), py01 (Counter), py08 (sorting records).
# <<< HIDE
