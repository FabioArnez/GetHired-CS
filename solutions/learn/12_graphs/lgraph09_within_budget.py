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

# >>> HIDE
HINTS = [
    "First blank: `cost` belongs to the node with the smallest known cost of all unsettled nodes. If even "
    "that is more than the budget, no later node can be within it.",
    "The first blank is `if cost > budget: break`. It must come before `done.add(node)`, or a node that is "
    "too expensive ends up in the answer.",
    "Second blank: the route to `nb` through `node` costs `cost + w`. Relax the edge: compare that with "
    "`best[nb]`.",
    "The second blank is the relaxation of the lesson: `if cost + w < best[nb]:`, then `best[nb] = cost + w` "
    "and `heapq.heappush(heap, (cost + w, nb))`.",
]
# <<< HIDE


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
        # >>> SOLUTION
        if cost > budget:
            break
        # <<< SOLUTION
        done.add(node)  # settled, and within the budget
        for nb, w in roads[node]:  # 3. relax the edges that leave it
            # Is the route to `nb` through `node` cheaper than the best one known so far? Then write its
            # cost down and put an entry for `nb` on the heap.
            # >>> SOLUTION
            if cost + w < best[nb]:
                best[nb] = cost + w
                heapq.heappush(heap, (cost + w, nb))
            # <<< SOLUTION
    return sorted(done)


# >>> HIDE
# Notes
# -----
# Complexity: O((V + E) log V) in the worst case. With a small budget only the nodes within it are settled,
#   and only their edges are relaxed, however large the graph is.
# The twist was the early stop. It is the same fact that lets the lesson's search stop at its target: nodes
#   leave the heap in order of cost, so the first one over the budget proves that all the rest are too.
# `break` must come before `done.add(node)`, or the first node over the budget ends up in the answer.
# `continue` in place of `break` gives the same answer: the entries that are left are popped one by one and
#   thrown away. `break` leaves them in the heap and saves that work.
# Costs of 0 are fine. A negative cost would break the early stop together with everything else: a node
#   over the budget could lead to one within it.
# Follow-up: return each node with its cost. `best` has them: {node: best[node] for node in done}.
# <<< HIDE
