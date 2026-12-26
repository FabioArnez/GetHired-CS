"""alg59 · Network Delay Time  (medium · 30 min)

Pattern: Dijkstra with heapq (lazy deletion of stale entries)     Similar: LeetCode 743
Why it matters: single-source shortest paths with non-negative weights is the algorithm
behind routing, path planning on weighted maps and cost-to-go tables in robotics. You
should be able to write Dijkstra with heapq from memory and explain the stale-entry check.

Problem
-------
A network has `n` nodes labelled 1..n. `times` lists directed edges [u, v, w]: a signal
sent from u reaches v after w >= 0 time units. A signal is sent from node `k` at time 0
and travels along every edge.

Implement `network_delay_time(times: list[list[int]], n: int, k: int) -> int`: the time
at which the LAST node receives the signal, i.e. the largest shortest-path distance from
k. Return -1 if some node never receives it. Edges may repeat with different weights and
may be self-loops.

Examples
--------
    network_delay_time([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2)  ->  2
    network_delay_time([[1, 2, 1]], 2, 1)                        ->  1
    network_delay_time([[1, 2, 1]], 2, 2)                        ->  -1    # edges are one-way
    network_delay_time([], 1, 1)                                 ->  0

Constraints
-----------
1 <= n <= 5000; 0 <= len(times) <= 5 * 10^4; 0 <= w <= 1000.

Aim for
-------
O((V + E) log V) with a binary heap (heapq). Bellman-Ford is O(V * E): too slow here.
"""

from __future__ import annotations

import heapq


def network_delay_time(times: list[list[int]], n: int, k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
