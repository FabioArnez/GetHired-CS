"""lrust06 · Rank by Points, Then by Name  (easy · 12 min)

Lesson: Containers and what they cost (learn/00r_how_rust_runs)
Kind: write it yourself.

Problem
-------
`results` is a list of [name, points] pairs. Return the names from the most points to the fewest. Names with the same
points come in alphabetical order.

Examples
--------
    ranked([("mia", 7), ("ben", 9), ("ada", 7)])   ->  ["ben", "ada", "mia"]
    ranked([])                                     ->  []

Constraints
-----------
0 <= len(results) <= 10^5. All names are different and consist of lower-case letters.

Aim for
-------
O(n log n) time.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Take a copy of the pairs that you may sort: `let mut ordered = results.to_vec();`",
    "`sort_by(|a, b| ...)` wants an Ordering. More points first is `b.1.cmp(&a.1)`.",
    "Ties: `.then(a.0.cmp(&b.0))`, or `.then_with(...)`. Then collect the names.",
]
# <<< HIDE


def ranked(results: list[tuple[str, int]]) -> list[str]:
    # >>> SOLUTION
    ordered = sorted(results, key=lambda pair: (-pair[1], pair[0]))
    return [name for name, _ in ordered]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) time, O(n) space. The minus sign turns the order of the points around.
# <<< HIDE
