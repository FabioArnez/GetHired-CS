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


def can_travel(n: int, roads: list[list[int]], start: int, goal: int, closed: set[int]) -> bool:
    # TODO: your code here
    raise NotImplementedError
