"""lpy05 · Where Does Each One First Appear?  (easy · 8 min)

Lesson: Dicts and sets: finding without searching (learn/02_python_structures)
Kind: complete the missing lines. Both loops are given.

Problem
-------
`items` and `queries` are lists of strings. For each query, in order, give the first position at which that
string appears in `items`, or -1 if it does not appear at all.

Examples
--------
    first_positions(["b", "a", "b", "c"], ["b", "c", "z"])   ->  [0, 3, -1]
    first_positions(["x", "x"], ["x", "x"])                   ->  [0, 0]
    first_positions([], ["q"])                                ->  [-1]
    first_positions(["q"], [])                                ->  []

Aim for
-------
O(n + q) time for n items and q queries: build a dict once, then answer every query with one lookup.
Searching the list for each query (`items.index(query)`) would be O(n * q).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Step 3: the dict must keep the first position of each item. So store `i` only when the item is not a "
    "key of the dict yet.",
    "`if item not in where: where[item] = i`. In one line: `where.setdefault(item, i)`, which stores only when "
    "the key is missing.",
    "Step 5: `where[query]` would raise KeyError for a string that never appeared. `where.get(query, -1)` "
    "returns -1 instead, and stores nothing.",
    "The two missing pieces: `if item not in where: where[item] = i` and `answers.append(where.get(query, -1))`.",
]
# <<< HIDE


def first_positions(items: list[str], queries: list[str]) -> list[int]:
    where: dict[str, int] = {}  # 1. the lookup table: item -> the first position where it appears
    for i, item in enumerate(items):  # 2. build the table in one pass over the items
        # 3. store position i for this item, unless the item already has a position (an earlier one).
        # >>> SOLUTION
        if item not in where:
            where[item] = i
        # <<< SOLUTION
    answers: list[int] = []
    for query in queries:  # 4. one lookup per query: no searching
        # 5. append the position stored for this query, or -1 if the query is not a key of the table.
        # >>> SOLUTION
        answers.append(where.get(query, -1))
        # <<< SOLUTION
    return answers


# >>> HIDE
# Notes
# -----
# Complexity: O(n + q) time on average, O(d) extra space for d distinct items.
# The twist: `where[item] = i` alone would overwrite, and leave the LAST position of each item in the table.
#   "First" needs the check `item not in where` (or `setdefault`).
# Why not `items.index(query)`? It gives the same answers, but each call compares from the left, up to n
#   comparisons, and it raises ValueError for a missing string. The dict pays O(n) once and then answers
#   each query in O(1) on average. This is the trade of every hash table: memory for time.
# `get` against `setdefault`: `where.get(query, -1)` only reads. `where.setdefault(query, -1)` would also
#   store -1 for every unknown query, and the table would grow with rubbish.
# Follow-ups: the last position instead (drop the check); all positions of each item (the value becomes a
#   list; `collections.defaultdict(list)` removes the "is the key there yet?" test).
# <<< HIDE
