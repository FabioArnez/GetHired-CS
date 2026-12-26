"""lgraph01 · Where One-Way Streets Lead  (easy · 8 min)

Lesson: Graphs: who is connected to whom (learn/12_graphs)
Kind: complete the missing lines. The loop is given.

Problem
-------
A town has `n` junctions, numbered 0 to n - 1. Every pair `(u, v)` in `streets` is a one-way street: a car may
drive from `u` to `v`, and not from `v` to `u` (unless the list also holds the pair `(v, u)`).

Return the junctions that a car starting at junction `start` can get to, as a sorted list. The junction `start`
itself counts.

Examples
--------
    one_way_reach(4, [(0, 1), (1, 2), (3, 0)], 0)   ->  [0, 1, 2]      (no street leads to 3)
    one_way_reach(4, [(0, 1), (1, 2), (3, 0)], 3)   ->  [0, 1, 2, 3]
    one_way_reach(3, [(0, 1), (1, 2), (2, 0)], 1)   ->  [0, 1, 2]      (a ring: the walk must not go round for ever)
    one_way_reach(3, [(0, 1), (1, 0)], 2)           ->  [2]

Aim for
-------
O(n + len(streets)) time and space: every junction is taken off the stack once, every street is looked at once.
"""

from __future__ import annotations


def one_way_reach(n: int, streets: list[tuple[int, int]], start: int) -> list[int]:
    adj: list[list[int]] = [[] for _ in range(n)]  # adj[u]: the junctions one street away from u
    for u, v in streets:
        # A street leads from u to v, and not back. Enter it in the adjacency list.
        # TODO: your code here
        raise NotImplementedError
    seen = {start}  # 1. start: marked, and on the stack
    stack = [start]
    while stack:  # 4. repeat until nothing waits
        node = stack.pop()  # 2. take a node
        for nb in adj[node]:  # 3. look at each neighbour:
            # a neighbour that has not been seen is marked and put on the stack
            # TODO: your code here
            raise NotImplementedError
    return sorted(seen)
