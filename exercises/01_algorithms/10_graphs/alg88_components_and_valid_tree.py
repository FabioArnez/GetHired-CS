"""alg88 · Connected Components and Graph Valid Tree  (medium · 20 min)

Pattern: union-find or iterative BFS; tree = n - 1 edges + connected   Similar: LeetCode 323, 261
(Both are LeetCode Premium problems; NeetCode hosts free versions.)
Why it matters: counting components and recognising a tree are the two most basic questions
about an undirected graph, and they come up inside bigger problems: clustering by linking
similar items, checking that a set of links forms a single network with no redundant loop,
or validating a skeleton or kinematic tree before you traverse it.

Problem
-------
An undirected graph has nodes 0 .. n - 1 (n >= 1). Each pair [u, v] in `edges` is an
undirected edge between u and v. There are no self-loops ([u, u]) and no repeated edges
(neither [u, v] twice nor both [u, v] and [v, u]).

Implement two functions:
  * `count_components(n: int, edges: list[list[int]]) -> int`: the number of connected
    components. A node with no edges is a component on its own.
  * `valid_tree(n: int, edges: list[list[int]]) -> bool`: True iff the graph is a tree, i.e.
    it is connected AND has no cycle. A single node with no edges is a tree.

Examples
--------
    count_components(6, [[0, 1], [2, 3], [3, 4]])        ->  3     # {0, 1}, {2, 3, 4}, {5}
    count_components(3, [])                              ->  3
    valid_tree(5, [[0, 1], [1, 2], [1, 3], [3, 4]])      ->  True
    valid_tree(5, [[0, 1], [1, 2], [2, 0], [3, 4]])      ->  False  # n - 1 edges, but the
                                                                    # cycle 0-1-2 cuts off {3, 4}
    valid_tree(4, [[0, 1], [2, 3]])                      ->  False  # two pieces
    valid_tree(1, [])                                    ->  True

Constraints
-----------
1 <= n <= 10^5; 0 <= len(edges) <= 2 * 10^5; 0 <= u, v < n. The graph can be one long
path, so a recursive DFS (or a recursive find() on unbalanced union-find trees) can go up
to n calls deep: keep the traversal iterative.

Aim for
-------
O(n + E) time (or O((n + E) alpha(n)) with union-find), O(n + E) space.
"""

from __future__ import annotations

from collections import deque


def count_components(n: int, edges: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError


def valid_tree(n: int, edges: list[list[int]]) -> bool:
    # TODO: your code here
    raise NotImplementedError
