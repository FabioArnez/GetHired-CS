"""alg55 · Clone a Graph  (medium · 25 min)

Pattern: graph traversal with an original -> copy map            Similar: LeetCode 133
Why it matters: deep-copying anything with shared references or cycles (object graphs,
computation graphs, scene graphs) needs the same trick as copy.deepcopy's `memo`: map each
original to its copy BEFORE following edges, or cycles loop forever.

Problem
-------
`Node`, `build_graph` and `to_adj_list` are given below the hints. A `Node` has an int
`val` and a list `neighbors` of Nodes.

Implement `clone_graph(node: Node | None) -> Node | None`: return a deep copy of the
connected, undirected graph that contains `node`, i.e. the copy of `node` in a graph made
entirely of NEW Node objects with the same values and the same neighbour lists (same
order). The original graph must be left unchanged. `clone_graph(None)` returns None.

The tests build graphs with `build_graph(adj)`, where node i + 1 has the neighbours adj[i]
(values are 1..n, LeetCode style), and read your copy back with `to_adj_list`.

Examples
--------
    g = build_graph([[2, 4], [1, 3], [2, 4], [1, 3]])     # a square 1-2-3-4-1
    c = clone_graph(g)
    to_adj_list(c)  ->  [[2, 4], [1, 3], [2, 4], [1, 3]]   and c is not g
    to_adj_list(clone_graph(build_graph([[]])))  ->  [[]]
    clone_graph(None)  ->  None

Constraints
-----------
0 <= number of nodes <= 100; no self-loops or repeated edges; the graph is connected.

Aim for
-------
O(V + E) time and O(V) extra space.
"""

from __future__ import annotations

from collections import deque

# >>> HIDE
HINTS = [
    "Copying node by node is easy; the problem is cycles and shared neighbours. How do you know "
    "whether a node has already been copied, and how do you find its copy?",
    "Keep {{a dict copies = {original: copy} :: an unordered_map copies from the original's pointer "
    "to its copy :: a HashMap copies from the original's address (Rc::as_ptr) to its copy}}. It is "
    "both your visited set and the lookup you need to wire the copied edges.",
    "BFS: copies = {node: Node(node.val)}; queue = [node]. Pop cur; for each nb in cur.neighbors: "
    "if nb not in copies, create its copy and enqueue nb; then append copies[nb] to "
    "copies[cur].neighbors.",
]
# <<< HIDE


# ----------------------------------------------------------------------------- given (do not edit)


class Node:
    """A graph node. Nodes compare and hash by identity, so they can be dict keys."""

    def __init__(self, val: int = 0, neighbors: list[Node] | None = None) -> None:
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

    def __repr__(self) -> str:
        return f"Node({self.val}, neighbors={[nb.val for nb in self.neighbors]})"


def build_graph(adj: list[list[int]]) -> Node | None:
    """Node i + 1 gets the neighbours adj[i] (values 1..n). Returns node 1, or None if adj is empty."""
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def to_adj_list(node: Node | None) -> list[list[int]]:
    """Inverse of build_graph for the nodes reachable from `node` (their values must be 1..n)."""
    if node is None:
        return []
    seen, stack = {node}, [node]
    while stack:
        cur = stack.pop()
        for nb in cur.neighbors:
            if nb not in seen:
                seen.add(nb)
                stack.append(nb)
    by_val = {n.val: n for n in seen}
    return [[nb.val for nb in by_val[v].neighbors] for v in range(1, len(by_val) + 1)]


# ----------------------------------------------------------------------------- your code


def clone_graph(node: Node | None) -> Node | None:
    # >>> SOLUTION
    if node is None:
        return None
    # original -> copy. Creating the copy BEFORE exploring from it is what makes cycles safe:
    # when the walk comes back to a node, the dict already has its copy.
    copies: dict[Node, Node] = {node: Node(node.val)}
    queue = deque([node])
    while queue:
        cur = queue.popleft()
        for nb in cur.neighbors:
            if nb not in copies:  # first time we meet nb: copy it and schedule it
                copies[nb] = Node(nb.val)
                queue.append(nb)
            copies[cur].neighbors.append(copies[nb])  # wire the edge between the COPIES, same order
    return copies[node]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) time (each node is dequeued once, each adjacency entry read once),
#   O(V) extra space for the map and the queue.
#
# Pitfalls:
#   * Node(node.val, node.neighbors): a shallow copy whose neighbours are ORIGINAL nodes.
#   * Recursing into a neighbour before registering the current copy in the dict: infinite
#     recursion on the first cycle.
#   * Keying the dict by value works only because values are unique here; keying by the node
#     itself (identity) works for any graph.
#
# Recursive DFS version (fine for small graphs; mind the recursion limit on long paths):
#     def dfs(n):
#         if n in copies: return copies[n]
#         copies[n] = Node(n.val)                       # register first!
#         copies[n].neighbors = [dfs(nb) for nb in n.neighbors]
#         return copies[n]
#
# Follow-ups interviewers like:
#   * copy.deepcopy(node) does this for you: it keeps a `memo` dict of id(original) -> copy for
#     exactly this reason. Worth saying, then implementing by hand.
#   * Copy a linked list with random pointers (LeetCode 138)? Same map, or the O(1)-space trick of
#     interleaving copies with the originals.
#   * Disconnected graph given as a list of nodes? Run the same loop from every node not yet copied.
# Related: alg46 (serialise a tree), alg54 (visited set on a grid), alg56 (graph from an edge list).
# <<< HIDE
