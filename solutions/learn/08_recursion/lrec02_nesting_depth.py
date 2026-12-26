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

# >>> HIDE
HINTS = [
    "Say the promise: nesting_depth(items) is the depth of the list `items`. What does it promise for a list inside `items`?",
    "Walk along `items` with a loop. For every item that is a list (`isinstance(item, list)`), call nesting_depth(item) and keep the largest answer.",
    "Start the largest inner depth at 0. A list that holds no list then needs no test of its own: the answer is 1 + 0.",
    "Return 1 + the largest inner depth. Do not recurse on `items[1:]`: a flat list of 100,000 numbers would need 100,000 frames.",
]
# <<< HIDE


def nesting_depth(items: list) -> int:
    # >>> SOLUTION
    deepest_inside = 0  # depth of the deepest list inside this one; 0 when there is none
    for item in items:  # the loop goes across this list
        if isinstance(item, list):
            depth = nesting_depth(item)  # the recursion goes down: trust the promise for the inner list
            if depth > deepest_inside:
                deepest_inside = depth
    return 1 + deepest_inside  # one step: this list is one level around the deepest one inside it
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: every integer is looked at once and every list gets one call, so O(total integers and lists)
#   time. Extra space is the call stack: as deep as the nesting, at most 200 frames here.
# The twist was the combining step. Counting adds the answers of the inner lists; depth takes the LARGEST of
#   them and adds 1 for the list itself. Many recursions differ only in that one step: add, take the largest,
#   or check that all agree.
# The base case is hidden: a list with no list inside makes no call, and 1 + 0 is its answer. That also makes
#   the empty list right without a special test.
# Loop across, recurse down. A "first item + rest of the list" recursion (nesting_depth(items[1:])) is as deep
#   as the list is long: RecursionError on a flat list of 100,000 numbers, and O(n^2) copying before that.
# Follow-up an interviewer may ask: "and without recursion?" Keep your own stack of (list, depth) pairs:
#   pop one, record its depth, push every inner list with depth + 1. That is what the call stack did for you.
# <<< HIDE
