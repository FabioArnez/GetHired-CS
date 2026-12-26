"""llab05 · Build Union-Find  (medium · 35 min)

Lesson: Lab: build union-find (learn/12_graphs)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `DisjointSets`: n items, numbered 0 to n - 1, sorted into groups. At first every item is a group
of its own. `union(a, b)` melts the group of a and the group of b into one, and `connected(a, b)` says whether
two items are in the same group. A group is never split again.

The groups are kept as a forest in one list, `self.parent`:

  * `self.parent[x]` is the parent of item x;
  * an item that is its own parent (`self.parent[x] == x`) is a root, and every group has exactly one root;
  * following the parents from x always ends at the root of the group of x, so two items are in the same group
    exactly when their walks end at the same root.

Keep the name `self.parent`, and keep it a plain list of n ints. The tests read it after your calls (to measure
how deep the trees are, and to see what `find` did to a path), and some tests write a forest of their own into
it and then call `find`. So `find` must work from `self.parent` alone. From step 3 on you need a second list:
call it `self.size`. For every item that is a root it holds the number of items in that root's tree. The entry
of an item that is not a root is never read. The number of groups is a third field, with a name of your choice
that is not the name of a method: a field `self.count` would hide the method `count`, and `d.count()` would
fail with "'int' object is not callable".

Interface. n is the number of items.

    DisjointSets(n)      n items, each alone in a group of its own (n >= 0)                      O(n)
    d.find(x)            the root of the group of x                                              see steps 3 and 4
    d.count()            the number of groups                                                    O(1)
    d.union(a, b)        join the group of a and the group of b. Returns True if two groups      two finds + O(1)
                         became one, and False if a and b were in one group already (then
                         nothing is linked and the count stays)
    d.connected(a, b)    True if a and b are in the same group (an item is connected to itself)  two finds
    d.size_of(x)         the number of items in the group of x                                   one find + O(1)
    d.groups()           all groups as a list of lists: every group in ascending order, and      n finds + O(n)
                         the groups in ascending order of their smallest item

`find`, `union`, `connected` and `size_of` raise `IndexError` for an item that is not one of 0 to n - 1.
Careful with negative numbers: `self.parent[-1]` is the last cell of the list and raises nothing by itself.

Step 2, which root goes under which: until step 3 it is your choice.

Step 3, union by size: `union` puts the root of the group with FEWER items under the root of the group with more
items. If both groups have the same number of items, the root of the group of b goes under the root of the group
of a. The tests check this in `self.parent`. It keeps every item within log2(n) parent steps of its root, so
`find` is O(log n).

Step 4, path compression: when `find(x)` has returned the root r, then x and every item that the walk from x
passed have r as their parent, and no other cell of `self.parent` has changed. `find` must not call itself: one
test plants a chain of 50 000 items, far deeper than the 1000 nested calls that Python allows. With steps 3 and
4 together, a long series of operations costs practically O(1) for each of them.

Examples
--------
    d = DisjointSets(6)
    d.count()              ->  6
    d.union(0, 1)          ->  True
    d.union(3, 4)          ->  True
    d.union(1, 0)          ->  False       0 and 1 are together already
    d.connected(1, 3)      ->  False
    d.union(1, 4)          ->  True        the roots 0 and 3 are linked, not the items 1 and 4
    d.connected(0, 3)      ->  True
    d.count()              ->  3
    d.size_of(3)           ->  4           (step 3)
    d.parent               ->  [0, 0, 2, 0, 3, 5]     (from step 3 on: each time a tie, so b's root went under a's)
    d.groups()             ->  [[0, 1, 3, 4], [2], [5]]

    d = DisjointSets(5)
    d.parent = [0, 0, 1, 2, 4]             a chain 3 -> 2 -> 1 -> 0 that a test wrote in, and a single item
    d.find(3)              ->  0
    d.parent               ->  [0, 0, 0, 0, 4]        (step 4: the whole path now hangs under the root)

Aim for
-------
The costs in the interface. `union` links two roots, never the two items it was given.
"""

from __future__ import annotations

STEPS = [
    "`__init__`, `find` and `count`: every item starts as its own root; `find` follows the parents to a root",
    "`union` and `connected`: one root goes under the other; `union` is False if they were together already",
    "`size_of` and union by size: the root of the smaller group goes under the root of the larger one",
    "path compression in `find`: every item of the walked path ends up under the root, without recursion",
    "`groups`: every group as an ascending list, the groups in order of their smallest item",
]


class DisjointSets:
    # --- step 1 (and step 3: the sizes)
    def __init__(self, n: int) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 1 (and step 4: path compression)
    def find(self, x: int) -> int:
        # TODO: your code here
        raise NotImplementedError

    def count(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2 (and step 3: by size)
    def union(self, a: int, b: int) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def connected(self, a: int, b: int) -> bool:
        # TODO: your code here
        raise NotImplementedError

    # --- step 3
    def size_of(self, x: int) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 5
    def groups(self) -> list[list[int]]:
        # TODO: your code here
        raise NotImplementedError
