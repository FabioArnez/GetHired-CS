"""alg60 · Redundant Connection  (medium · 25 min)

Pattern: union-find with path compression and union by rank    Similar: LeetCode 684
Why it matters: union-find answers "are these two already connected?" in near-constant
time while edges keep arriving: Kruskal's minimum spanning tree, clustering, connected
components of a streaming graph, merging duplicate records. It is short enough to write
from memory, and interviewers expect both optimizations.

Problem
-------
An undirected graph started as a tree on the nodes 1..n; then ONE extra edge between two
different existing nodes was added. You get the n edges as `edges` (each [u, v] with
u != v, no edge repeated).

Implement `find_redundant_connection(edges: list[list[int]]) -> list[int]`: an edge whose
removal leaves a tree on all n nodes. If several edges qualify, return the one that appears
LAST in `edges`. Return it exactly as given (same orientation [u, v]).

Examples
--------
    find_redundant_connection([[1, 2], [1, 3], [2, 3]])                  ->  [2, 3]
    find_redundant_connection([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]])  ->  [1, 4]

Constraints
-----------
3 <= n == len(edges) <= 10^5. The input can be a long path (1-2, 2-3, ...): a recursive
find() without union by rank recurses up to n levels deep and {{hits Python's recursion
limit :: may overflow
the call stack}}, so keep find() iterative or keep the trees shallow.

Aim for
-------
O(n alpha(n)), i.e. practically linear, with union-find. Removing each edge in turn and
checking connectivity is O(n^2).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Add the edges one by one. Which edge is the first to close a cycle, and why is it the "
    "LAST cycle edge in the input order?",
    "An edge (u, v) closes a cycle exactly when u and v are ALREADY connected by earlier edges. "
    "A union-find structure answers that in near-constant time.",
    "parent[x] = x for x from 0 to n; find(x) walks up to the root (compressing the path); for each "
    "edge: ru, rv = find(u), find(v); if ru == rv: return [u, v]; else attach the root of the "
    "smaller-rank tree under the other.",
]
# <<< HIDE


def find_redundant_connection(edges: list[list[int]]) -> list[int]:
    # >>> SOLUTION
    n = len(edges)
    parent = list(range(n + 1))  # parent[x] == x means x is the root (representative) of its set
    rank = [0] * (n + 1)  # an upper bound on the height of each root's tree

    def find(x: int) -> int:
        root = x
        while parent[root] != root:  # 1) walk up to the root
            root = parent[root]
        while x != root:  # 2) path compression: point every node on the way at the root
            nxt = parent[x]
            parent[x] = root
            x = nxt
        return root

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            # u and v are already connected: this edge closes the cycle. The cycle's other edges
            # all came earlier, so this is the last cycle edge in the input, as required.
            return [u, v]
        if rank[ru] < rank[rv]:  # union by rank: hang the shallower tree under the deeper one
            ru, rv = rv, ru
        parent[rv] = ru
        if rank[ru] == rank[rv]:
            rank[ru] += 1
    raise ValueError("no redundant edge: the input is a forest")
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n alpha(n)) time, where alpha is the inverse Ackermann function (< 5 for any
#   realistic n): effectively linear. O(n) space.
#   With only one of the two optimizations it is still O(log n) amortized per operation.
#
# Why "last in the input" comes for free: the graph has exactly one cycle, and removing any
# cycle edge leaves a tree. Processing edges in order, the cycle edges that appear earlier do
# not close anything (the cycle is not complete yet); the first edge that finds both ends
# already connected is the one appearing last among the cycle edges.
#
# Pitfalls:
#   * Recursive find (`if parent[x] != x: parent[x] = find(parent[x])`) without union by rank:
#     the first find on a long path recurses up to n levels deep and raises RecursionError.
#     With union by rank/size the trees stay O(log n) deep; an iterative find is safe either way.
#   * Comparing u and v instead of find(u) and find(v).
#   * Brute force (remove each edge, BFS for connectivity) is O(n^2): too slow for n = 10^5.
#
# Union-find template (worth memorizing):
#     parent = list(range(n)); size = [1] * n
#     def find(x):
#         while parent[x] != x:
#             parent[x] = parent[parent[x]]   # path halving: simpler, same bound
#             x = parent[x]
#         return x
#     def union(a, b):
#         a, b = find(a), find(b)
#         if a == b: return False
#         if size[a] < size[b]: a, b = b, a
#         parent[b] = a; size[a] += size[b]
#         return True
#
# Follow-ups interviewers like:
#   * Directed version (LeetCode 685): one node may have two parents; handle the "two parents"
#     candidate edges and the cycle case separately.
#   * Number of connected components after all edges? Count successful unions: n - unions.
#   * Minimum spanning tree? Kruskal: sort edges by weight, keep an edge iff union() succeeds.
#   * Why not DFS for every new edge? O(n) per check, O(n^2) overall.
# Related: alg54 (components by flood fill), alg56 (cycles in a directed graph), alg55,
# alg88 (count components; is the graph a tree?).
# <<< HIDE
