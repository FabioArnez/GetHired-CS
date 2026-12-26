"""lrun02 · How Many Different Lists?  (easy · 12 min)

Lesson: Names are labels, not boxes (learn/00_how_python_runs)
Kind: write it yourself.

Problem
-------
`items` is a list whose elements are lists of integers. Several positions of `items` may refer to the very same
list object, and two different list objects may have equal contents.

Return how many different list objects `items` refers to. Count objects, not values: two lists that are equal
but are not the same object count as two.

Do not change `items` or any of the lists in it.

Examples
--------
    a = [1, 2]
    b = [1, 2]                     # equal to a, but a second object
    count_objects([a, b])          ->  2
    count_objects([a, a, a])       ->  1
    count_objects([a, b, a, b])    ->  2
    count_objects([])              ->  0
    count_objects([[0] * 2] * 3)   ->  1     (one inner list, referred to three times)

Constraints
-----------
0 <= len(items) <= 300, so comparing every position with every earlier position is fast enough.

Aim for
-------
A correct answer with two nested loops. Decide first which comparison asks "is this the same object?".
"""

from __future__ import annotations


def count_objects(items: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
