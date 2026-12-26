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

# >>> HIDE
HINTS = [
    "count_components: start a traversal from every node that no earlier traversal has reached; "
    "each start is a new component. Or: begin with n singleton groups and merge the two groups "
    "of every edge's endpoints. Each SUCCESSFUL merge removes one component.",
    "valid_tree: a tree on n nodes has exactly n - 1 edges. With exactly n - 1 edges, 'connected' "
    "and 'acyclic' are equivalent, so check the edge count first, then just one of the two.",
    "Union-find: parent[x] = x for every node x; components = n; for u, v in edges: ru, rv = "
    "find(u), find(v); if ru != rv: parent[ru] = rv; components -= 1. valid_tree: len(edges) == n - "
    "1 and (BFS from 0 reaches all n nodes, or components == 1).",
]
# <<< HIDE


def count_components(n: int, edges: list[list[int]]) -> int:
    # >>> SOLUTION
    # Union-find: start with n singletons; each edge that joins two different sets removes one.
    parent = list(range(n))
    size = [1] * n

    def find(x: int) -> int:
        while parent[x] != x:  # iterative: no recursion depth to worry about
            parent[x] = parent[parent[x]]  # path halving keeps the trees shallow
            x = parent[x]
        return x

    components = n
    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            continue  # already connected: this edge closes a cycle, the count does not change
        if size[ru] < size[rv]:  # union by size: hang the smaller tree under the larger one
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        components -= 1
    return components
    # <<< SOLUTION


def valid_tree(n: int, edges: list[list[int]]) -> bool:
    # >>> SOLUTION
    # A tree on n nodes has exactly n - 1 edges. Fewer: it cannot be connected. More: it must
    # contain a cycle. With exactly n - 1 edges, connected <=> acyclic, so one check suffices.
    if len(edges) != n - 1:
        return False
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    seen[0] = True
    queue = deque([0])
    reached = 1
    while queue:  # BFS from node 0 (iterative, so a 10^5-node path is fine)
        u = queue.popleft()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                reached += 1
                queue.append(v)
    return reached == n
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: count_components O((n + E) alpha(n)) time with union-find (alpha < 5 in
#   practice), O(n) space. valid_tree O(n + E) time and space with the BFS (and O(1) when the
#   edge count already rules it out).
#
# The tree facts (worth saying out loud, they turn a "graph" question into arithmetic):
#   * A forest with c components on n nodes has exactly n - c edges. Each edge you add either
#     merges two components (count drops by one) or closes a cycle (count unchanged).
#   * So a graph is a tree <=> connected and acyclic <=> n - 1 edges and connected
#     <=> n - 1 edges and acyclic. Any two of {connected, acyclic, n - 1 edges} imply the third.
#   * Hence the early exit: len(edges) != n - 1 answers False in O(1), and with exactly n - 1
#     edges you only need ONE of the two checks. Checking only the edge count is the classic
#     bug: [[0, 1], [1, 2], [2, 0], [3, 4]] has 4 = n - 1 edges and is not a tree.
#   * Without the early exit, a DFS cycle check on an undirected graph must skip the edge back
#     to the parent (u -> v -> u is not a cycle), which is fiddly; union-find just asks
#     "are u and v already connected?" for each edge.
#
# Union-find vs BFS/DFS:
#   * Union-find needs no adjacency list, processes edges one at a time (streaming), and answers
#     "how many components now?" after every edge. It cannot easily list a component's members
#     or a path between two nodes.
#   * BFS/DFS builds the adjacency list (O(n + E) memory), then gives you components, paths,
#     distances (BFS) or a spanning tree. It does not handle edges arriving over time without
#     restarting.
#   * Either way, keep it iterative in Python: a 10^5-node path breaks recursive DFS and a
#     recursive find() on unbalanced trees.
#
# Follow-ups interviewers like:
#   * Directed version ("is this a rooted tree?"): exactly one node with in-degree 0, every other
#     node in-degree 1, and all nodes reachable from the root.
#   * Which edge makes it not a tree? See alg60 (the last edge that closes a cycle).
#   * Components after each added edge (online)? Union-find, report `components` after each edge.
#   * Number of edges to add to connect everything? components - 1.
# Related: alg54 (components by flood fill on a grid), alg60 (union-find), alg56 (cycles in a
# DIRECTED graph need the three-colour DFS or Kahn instead).
# <<< HIDE
