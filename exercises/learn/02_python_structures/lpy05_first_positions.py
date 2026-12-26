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


def first_positions(items: list[str], queries: list[str]) -> list[int]:
    where: dict[str, int] = {}  # 1. the lookup table: item -> the first position where it appears
    for i, item in enumerate(items):  # 2. build the table in one pass over the items
        # 3. store position i for this item, unless the item already has a position (an earlier one).
        # TODO: your code here
        raise NotImplementedError
    answers: list[int] = []
    for query in queries:  # 4. one lookup per query: no searching
        # 5. append the position stored for this query, or -1 if the query is not a key of the table.
        # TODO: your code here
        raise NotImplementedError
    return answers
