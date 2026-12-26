"""lgraph09 · Within Budget  (easy · 8 min)

Lesson: Weighted graphs: the cheapest route (learn/12_graphs)
Kind: complete the missing lines. The loop is given.

Problem
-------
`roads` is a weighted graph: a dict from every node to a list of `(neighbour, cost)` pairs, one for each road
that leaves the node. Roads are one-way, costs are never negative, and every node is a key of the dict.

Return the nodes whose cheapest route from `start` costs at most `budget`, in sorted order. `start` itself
costs 0, so it belongs to the answer whenever `budget` is not negative.

The search of the lesson hands out the nodes in order of cost. So it can stop at the first node that costs
more than the budget: every node after it costs at least as much.

Examples
--------
    roads = {"P": [("Q", 2), ("R", 7)], "Q": [("R", 3), ("U", 8)], "R": [("U", 1)], "U": []}

    within_budget(roads, "P", 5)    ->  ['P', 'Q', 'R']         (R costs 5 by way of Q, not 7)
    within_budget(roads, "P", 6)    ->  ['P', 'Q', 'R', 'U']
    within_budget(roads, "P", 1)    ->  ['P']
    within_budget(roads, "R", 10)   ->  ['R', 'U']              (no road leads back to P or Q)

Aim for
-------
O((V + E) log V) time in the worst case, and far less when the budget is small: the roads of a node that
costs more than the budget must never be looked at.
"""

from __future__ import annotations

import heapq


def within_budget(roads: dict[str, list[tuple[str, int]]], start: str, budget: int) -> list[str]:
    best = {town: float("inf") for town in roads}  # 1. the best cost known so far for every node
    best[start] = 0
    done: set[str] = set()  # the settled nodes
    heap = [(0, start)]
    while heap:
        cost, node = heapq.heappop(heap)  # 2. the smallest known cost comes out first
        if node in done:  # a stale entry: skip it
            continue
        # The nodes come out in order of cost. If this one costs more than the budget, the search is over.
        # TODO: your code here
        raise NotImplementedError
        done.add(node)  # settled, and within the budget
        for nb, w in roads[node]:  # 3. relax the edges that leave it
            # Is the route to `nb` through `node` cheaper than the best one known so far? Then write its
            # cost down and put an entry for `nb` on the heap.
            # TODO: your code here
            raise NotImplementedError
    return sorted(done)
