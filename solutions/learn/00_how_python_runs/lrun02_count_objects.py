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

# >>> HIDE
HINTS = [
    "Two operators compare lists. One asks 'equal contents?', the other asks 'the very same object?'. "
    "Which of them does this problem need?",
    "Count a position only when no earlier position refers to the same object. Then every object is counted "
    "exactly once, at the first position that refers to it.",
    "`x in some_list` compares with `==`, so it cannot be used here: an equal twin would look as if it had "
    "been seen already.",
    "For each j, loop i over range(j) and test `items[i] is items[j]`. If no i matches, add 1 to the count.",
]
# <<< HIDE


def count_objects(items: list[list[int]]) -> int:
    # >>> SOLUTION
    count = 0
    for j in range(len(items)):
        seen_earlier = False
        for i in range(j):  # every earlier position
            if items[i] is items[j]:  # `is`: the same object. `==` would also match an equal twin.
                seen_earlier = True
        if not seen_earlier:
            count += 1  # the first position that refers to this object
    return count
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: the lesson used `is` on two names; here the "names" are the positions of a list. A position is
#   tied to an object exactly as a name is, so `items[i] is items[j]` asks whether two positions share one object.
# `==` gives wrong answers on [a, b] with a == b: it reports 1 list where there are 2.
#   The same goes for everything built on `==`: `x in seen`, `seen.count(x)`, `seen.index(x)`.
# Cost: about n * n / 2 comparisons for n positions. Each `is` takes one step, however long the lists are,
#   while each `==` would walk through the two lists.
# A shorter solution: `len({id(x) for x in items})`. `id(x)` is a number that identifies the object, and no two
#   objects that are alive at the same time share one. It is safe here because `items` keeps every list alive.
#   (The braces build a set, which a later module teaches.)
# Try it on the two grids of the next lesson: count_objects([[0] * 3] * 3) is 1, and
#   count_objects([[0] * 3 for _ in range(3)]) is 3. That difference is the best-known trap in Python.
# <<< HIDE
