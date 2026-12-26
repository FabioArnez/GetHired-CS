"""alg60 · Redundant Connection  (medium · 25 min)

Pattern: union-find with path compression and union by rank    Similar: LeetCode 684
Why it matters: union-find answers "are these two already connected?" in near-constant
time while edges keep arriving: Kruskal's minimum spanning tree, clustering, connected
components of a streaming graph, merging duplicate records. It is short enough to write
from memory, and interviewers expect both optimisations.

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
find() without union by rank recurses up to n levels deep and hits Python's recursion
limit, so keep find() iterative or keep the trees shallow.

Aim for
-------
O(n alpha(n)), i.e. practically linear, with union-find. Removing each edge in turn and
checking connectivity is O(n^2).
"""

from __future__ import annotations


def find_redundant_connection(edges: list[list[int]]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
