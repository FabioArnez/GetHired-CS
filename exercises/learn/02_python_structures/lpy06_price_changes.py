"""lpy06 · What Changed Between Two Price Lists?  (easy · 15 min)

Lesson: Dicts and sets: finding without searching (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
A price list is a list of tuples `(name, price)`. A name appears at most once in a price list, and the entries
are in no particular order. You are given yesterday's list `old` and today's list `new`.

Return a tuple of three lists of names, `(added, removed, changed)`:

  * added:    the names that are in `new` but not in `old`
  * removed:  the names that are in `old` but not in `new`
  * changed:  the names that are in both, with a different price

Each of the three lists must be sorted alphabetically (the order `sorted` gives).

Examples
--------
    old = [("tea", 3), ("milk", 2), ("jam", 5)]
    new = [("jam", 6), ("tea", 3), ("rice", 4)]
    price_changes(old, new)                    ->  (["rice"], ["milk"], ["jam"])

    price_changes([], [("a", 1)])              ->  (["a"], [], [])
    price_changes([("a", 1)], [("a", 1)])      ->  ([], [], [])
    price_changes([("b", 1), ("a", 1)], [])    ->  ([], ["a", "b"], [])

Constraints
-----------
0 <= len(old), len(new) <= 10^5. Names are strings, prices are whole numbers.

Aim for
-------
O(n + m) time on average to find the three groups, plus the sorting of the answers. Searching one list for
every name of the other list would be O(n * m).
"""

from __future__ import annotations


def price_changes(
    old: list[tuple[str, int]], new: list[tuple[str, int]]
) -> tuple[list[str], list[str], list[str]]:
    # TODO: your code here
    raise NotImplementedError
