"""lgraph02 · Round the Closed Junctions  (easy · 15 min)

Lesson: Graphs: who is connected to whom (learn/12_graphs)
Kind: write it yourself.

Problem
-------
A road network has `n` junctions, numbered 0 to n - 1. Every pair `[u, v]` in `roads` is a two-way road between
the junctions `u` and `v`. The junctions in the set `closed` are shut for repairs: nobody may enter them or pass
through them.

Return `True` if it is possible to travel from `start` to `goal` along the roads without touching a closed
junction, and `False` otherwise. If `start` or `goal` is closed itself, the answer is `False`. If `start` and
`goal` are the same open junction, the answer is `True`.

Do not change `roads` or `closed`.

Examples
--------
    can_travel(4, [[0, 1], [1, 2], [2, 3]], 0, 3, set())           ->  True
    can_travel(4, [[0, 1], [1, 2], [2, 3]], 0, 3, {2})             ->  False   (2 was the only way through)
    can_travel(4, [[0, 1], [1, 3], [0, 2], [2, 3]], 0, 3, {1})     ->  True    (round the other side: 0, 2, 3)
    can_travel(4, [[0, 1], [1, 2], [2, 3]], 3, 0, set())           ->  True    (roads work in both directions)
    can_travel(3, [[0, 1]], 0, 2, set())                           ->  False   (no road leads to 2)
    can_travel(3, [[0, 1]], 1, 1, set())                           ->  True
    can_travel(3, [[0, 1]], 0, 1, {0})                             ->  False   (the start is closed)

Constraints
-----------
1 <= n <= 10^5; 0 <= len(roads) <= 2 * 10^5; 0 <= u, v, start, goal < n; a road may be listed more than once.
The network can be one long chain of junctions, so a recursive walk would need more waiting calls than Python
allows (about 1000): keep the junctions that wait in a stack of your own.

Aim for
-------
O(n + len(roads)) time and space: build the adjacency list once, then one walk from `start`.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Two jobs: first turn the list of roads into an adjacency list, then walk from `start` with a stack and a "
    "`seen` set.",
    "With junctions numbered 0 to n - 1, `adj = [[] for _ in range(n)]` gives every junction its own list. "
    "A two-way road goes in twice: `adj[u].append(v)` and `adj[v].append(u)`.",
    "A closed junction must never get onto the stack. Test it at the place where you test `seen`: "
    "`if nb not in seen and nb not in closed:`.",
    "Deal with a closed `start` or `goal` before the walk (`return False`). In the walk, return True as soon as "
    "the node taken off the stack is `goal`; if the stack runs empty, return False.",
]
# <<< HIDE


def can_travel(n: int, roads: list[list[int]], start: int, goal: int, closed: set[int]) -> bool:
    # >>> SOLUTION
    if start in closed or goal in closed:
        return False
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in roads:
        adj[u].append(v)
        adj[v].append(u)  # a two-way road is entered in both directions
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        if node == goal:
            return True  # no need to walk the rest
        for nb in adj[node]:
            if nb not in seen and nb not in closed:  # a closed junction never gets onto the stack
                seen.add(nb)
                stack.append(nb)
    return False
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + E) time and space for E roads. Building the adjacency list is O(n + E), the walk takes every
#   junction off the stack at most once and looks at every road at most twice.
# The twists: the graph arrives as a list of edges, so you build `adj` yourself (both directions, or a route
#   that has to use a road "backwards" is missed), and some nodes are forbidden.
# Another way to forbid them: start with `seen = set(closed)` and then add `start`. A closed junction then looks
#   like one that has been visited already, and the walk needs no second test. Make a new set for this: adding
#   to `closed` itself would change the caller's set.
# Returning at the goal is an early exit, not a different algorithm. The worst case is the same.
# `[[]] * n` would be one list shared by all n positions (the lesson on "change or new"): every road would land
#   in the same list.
# Follow-up an interviewer may ask: "and the shortest such route?" A walk with a stack finds a route, not the
#   shortest one. That needs a queue: the lesson on breadth-first search.
# <<< HIDE
