"""lcpp06 · Rank by Points, Then by Name  (easy · 12 min)

Lesson: Containers and what they cost (learn/00c_how_cpp_runs)
Kind: write it yourself.

Problem
-------
`results` is a list of [name, points] pairs. Return the names from the most points to the fewest. Names with the same
points come in alphabetical order.

Examples
--------
    rank([("mia", 7), ("ben", 9), ("ada", 7)])   ->  ["ben", "ada", "mia"]
    rank([])                                     ->  []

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
    "Copy the pairs into a vector of your own and sort it, then collect the names.",
    "The comparison gets two pairs a and b and says whether a comes first. Points first: a.second > b.second.",
    "If the points are equal, decide by the name: a.first < b.first.",
]
# <<< HIDE


def rank(results: list[tuple[str, int]]) -> list[str]:
    # >>> SOLUTION
    ordered = sorted(results, key=lambda pair: (-pair[1], pair[0]))
    return [name for name, _ in ordered]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) time, O(n) space. The minus sign turns the order of the points around.
# <<< HIDE
