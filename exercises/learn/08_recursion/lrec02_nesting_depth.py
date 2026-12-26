"""lrec02 · How Deep Is the Nesting?  (easy · 15 min)

Lesson: A function that calls itself: the call stack (learn/08_recursion)
Kind: write it yourself.

Problem
-------
`items` is a list whose items are integers or lists of the same kind, nested to any depth. Return its nesting
depth: a list that holds no list has depth 1, and any other list is one deeper than the deepest list it holds.
An empty list is a list, so its depth is 1.

Do not modify `items`.

Examples
--------
    nesting_depth([4, 5, 6])               ->  1
    nesting_depth([])                      ->  1
    nesting_depth([1, [2, 3], 4])          ->  2
    nesting_depth([1, [2, [3, []]], [5]])  ->  4    (the empty list sits inside three other lists)
    nesting_depth([[[]], [[[7]]]])         ->  4

Constraints
-----------
At most 10^5 integers and lists in all, and a single list may hold all of them. The depth is at most 200.

Aim for
-------
O(total number of integers and lists) time, and a call stack that is only as deep as the nesting.
"""

from __future__ import annotations


def nesting_depth(items: list) -> int:
    # TODO: your code here
    raise NotImplementedError
