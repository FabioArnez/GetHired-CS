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

# >>> HIDE
# gym: property DisjointSets.parent
HINTS = [
    "Steps 1 and 2: `self.parent = list(range(n))` makes every item its own parent, and a number of your own "
    "(`self.groups_left = n`) is the count. `find(x)`: refuse x unless `0 <= x < len(self.parent)`, then "
    "`while self.parent[x] != x: x = self.parent[x]` and return x. `union(a, b)`: find both roots first. If they "
    "are the same item, return False. Otherwise write one ROOT under the other (`self.parent[rb] = ra`), take 1 "
    "off the count and return True. Writing `self.parent[a] = b` would tear a out of its own group.",
    "Step 3: add `self.size = [1] * n` to `__init__`. In `union`, after the two finds and the test for equal "
    "roots: if `self.size[ra] < self.size[rb]`, swap the two names (`ra, rb = rb, ra`), so that `ra` is always "
    "the root that stays. Then hang `rb` under `ra` and add `self.size[rb]` to `self.size[ra]`. With `<` and not "
    "`<=`, a tie keeps a's root on top. `size_of(x)` is `self.size[self.find(x)]`: only a root's entry is right.",
    "Step 4: two loops in `find`. The first one is your walk from step 1, but keep x: walk with a second name, "
    "`root`. The second loop starts at x again: while `self.parent[x] != root`, remember `self.parent[x]` in a "
    "local name, THEN write `self.parent[x] = root`, then go on from the item you remembered. Without the "
    "remembered name you would have cut off your own way up.",
    "Step 5: one pass over the items 0 to n - 1 in ascending order, with a dict from a root to the list of its "
    "items: `root = self.find(x)`, make an empty list for a root that is new, append x. Because x ascends, every "
    "list is in ascending order already, and a dict keeps its keys in the order they arrived, so the groups come "
    "out by their smallest item. Return `list(the_dict.values())`: nothing has to be sorted.",
]
# <<< HIDE


class DisjointSets:
    # --- step 1 (and step 3: the sizes)
    def __init__(self, n: int) -> None:
        # >>> SOLUTION
        self.parent = list(range(n))  # parent[x] == x: x is a root
        self.size = [1] * n  # size[r] is the number of items under the root r; stale for every other item
        self.groups_left = n  # the number of roots, so that count() is O(1)
        # <<< SOLUTION

    # --- step 1 (and step 4: path compression)
    def find(self, x: int) -> int:
        # >>> SOLUTION
        parent = self.parent
        if not 0 <= x < len(parent):  # parent[-1] would quietly read the last cell
            raise IndexError(f"no item {x}")
        root = x
        while parent[root] != root:  # first walk: only look for the root
            root = parent[root]
        while parent[x] != root:  # second walk: hang every item of the path under the root
            above = parent[x]  # save the way up before the link is overwritten
            parent[x] = root
            x = above
        return root
        # <<< SOLUTION

    def count(self) -> int:
        # >>> SOLUTION
        return self.groups_left
        # <<< SOLUTION

    # --- step 2 (and step 3: by size)
    def union(self, a: int, b: int) -> bool:
        # >>> SOLUTION
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False  # one group already: nothing to link, and neither the count nor a size may change
        if self.size[ra] < self.size[rb]:  # ra is the root that stays; `<` keeps a's root on top in a tie
            ra, rb = rb, ra
        self.parent[rb] = ra  # a root is re-hung, so its whole tree comes along
        self.size[ra] += self.size[rb]
        self.groups_left -= 1
        return True
        # <<< SOLUTION

    def connected(self, a: int, b: int) -> bool:
        # >>> SOLUTION
        return self.find(a) == self.find(b)
        # <<< SOLUTION

    # --- step 3
    def size_of(self, x: int) -> int:
        # >>> SOLUTION
        return self.size[self.find(x)]
        # <<< SOLUTION

    # --- step 5
    def groups(self) -> list[list[int]]:
        # >>> SOLUTION
        by_root: dict[int, list[int]] = {}
        for x in range(len(self.parent)):  # ascending, so every list and the order of the lists come out sorted
            root = self.find(x)
            if root not in by_root:
                by_root[root] = []
            by_root[root].append(x)
        return list(by_root.values())
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Costs: with union by size alone, `find` is O(log n). With path compression as well, m operations on n items
#   cost O(m * alpha(n)), where alpha is the inverse Ackermann function: it grows so slowly that it stays below
#   5 for any n a computer can hold. Say "practically constant per operation". Memory: two lists of n ints.
# Why by size keeps the trees shallow: an item gets one step deeper only when its root is hung under another
#   root, and that happens only to the group that is not the larger one. So each extra step at least doubles
#   the group the item is in, and a group cannot double more than log2(n) times.
# Why the ROOTS are linked: `parent[a] = b` moves a (and what hangs under a) into b's tree and leaves the rest
#   of a's old group behind. Only a root has its whole group below it.
# Common bugs: linking the items and not their roots; forgetting the test `ra == rb` (the count then drops for
#   a union that joined nothing, and with a size list the size is doubled); reading `size[x]` for an item that
#   is not a root; in the second walk of `find`, overwriting `parent[x]` before the old value is saved; a
#   recursive `find`, which is fine while the trees are shallow and breaks on a deep forest that came from
#   somewhere else.
# Variants an interviewer may name: "union by rank" compares an upper bound of the height in place of the
#   size (same guarantee; size has the advantage that `size_of` comes for free). "Path halving" does the
#   compression in one walk: every item on the path is hung under its grandparent. Same cost class.
# What Python offers instead: nothing in the standard library. When all links are known before the first
#   question, you do not need this structure: one depth-first or breadth-first walk per group writes a group
#   number at every node in O(V + E), and "connected?" is then a comparison of two numbers. Union-find earns
#   its place when links and questions are mixed. SciPy has `scipy.cluster.hierarchy.DisjointSet`.
# What it cannot do: take a link away again (a union forgets which link caused it), or say by which route two
#   items are connected (the trees are bookkeeping, and compression rewires them).
# Used in the gym by alg60 and alg88. Follow-up questions: "items that are not numbers?" (a dict from item to
#   number, or a dict as the parent table). "New items while it runs?" (append to both lists and add 1 to the
#   count). "Where else is it used?" (Kruskal's algorithm for the cheapest set of links that connects
#   everything, and wherever records are merged into clusters.)
# <<< HIDE
