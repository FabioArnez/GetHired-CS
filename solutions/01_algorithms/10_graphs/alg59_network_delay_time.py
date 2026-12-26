"""alg59 · Network Delay Time  (medium · 30 min)

Pattern: Dijkstra with {{heapq :: a heap}} (lazy deletion of stale entries)     Similar: LeetCode 743
Why it matters: single-source shortest paths with non-negative weights is the algorithm
behind routing, path planning on weighted maps and cost-to-go tables in robotics. You
should be able to write Dijkstra with {{heapq :: a heap}} from memory and explain the stale-entry check.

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
O((V + E) log V) with a binary heap ({{heapq :: `priority_queue` :: `BinaryHeap`}}). Bellman-Ford is O(V * E): too slow here.
"""

from __future__ import annotations

import heapq

# >>> HIDE
HINTS = [
    "You need the shortest time from k to every node, then the maximum of those times. Weights "
    "differ, so plain BFS is not enough. Which algorithm handles non-negative weights?",
    "Dijkstra: always settle the unsettled node with the smallest tentative time; a min-heap of "
    "(time, node){{ ::  (a priority_queue with greater<>) ::  (a BinaryHeap of Reverse)}} gives it "
    "in O(log) per step. Once a node is popped for the first time, its time is final.",
    "heap = [(0, k)]; dist = {}. Pop (d, u); if u in dist: continue (a stale entry); dist[u] = d; "
    "for (v, w) in graph[u]: if v not in dist: push (d + w, v). Answer: the largest value in dist if "
    "all n nodes are in it, otherwise -1.",
]
# <<< HIDE


def network_delay_time(times: list[list[int]], n: int, k: int) -> int:
    # >>> SOLUTION
    graph: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]  # 1-indexed adjacency list
    for u, v, w in times:
        graph[u].append((v, w))

    dist: dict[int, int] = {}  # settled nodes -> final shortest time
    heap = [(0, k)]  # (tentative time, node)
    while heap:
        d, u = heapq.heappop(heap)
        if u in dist:
            continue  # stale entry: u was already settled with a smaller (or equal) time
        dist[u] = d  # smallest time in the heap: nothing can reach u faster (weights >= 0)
        for v, w in graph[u]:
            if v not in dist:
                heapq.heappush(heap, (d + w, v))
    return max(dist.values()) if len(dist) == n else -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O((V + E) log E) = O((V + E) log V) time, O(V + E) space. Each edge pushes at most
#   one entry; each entry is popped once.
#
# Why the first pop is final: all weights are >= 0, so any other route to u leaves the heap
# through some node with time >= d, and can only get longer. With a NEGATIVE edge this breaks:
# use Bellman-Ford (O(V * E), also detects negative cycles).
#
# Lazy deletion: heapq has no decrease-key. Instead we push a new (better) entry and skip old
# entries when they are popped (`if u in dist: continue`). This is the standard Python idiom.
# The variant with a dist array that pushes only when d + w < best[v] prunes more entries.
#
# Pitfalls:
#   * Forgetting the stale-entry check: correct answers, but a node's edges get relaxed many times.
#   * Returning the time of the last POPPED node without checking that all n nodes were reached.
#   * 1-indexed nodes: size arrays n + 1, or you get IndexError on node n.
#   * Using BFS (ignores weights) or DFS (explores paths, exponential).
#
# Follow-ups interviewers like:
#   * All weights equal to 1? Plain BFS (alg58). Weights 0 or 1? 0-1 BFS with a deque
#     (appendleft for weight 0).
#   * Shortest path with at most K edges (LeetCode 787)? Bellman-Ford limited to K rounds, or
#     Dijkstra on (node, edges used) states.
#   * One target only? Stop when the target is popped. With a good heuristic, A* explores less.
#   * All pairs? Floyd-Warshall O(V^3), or Dijkstra from every node O(V (V + E) log V).
# Related: alg58 (BFS when all weights are equal), alg56 (DAG: shortest paths in topological
# order in O(V + E), even with negative weights), alg49 (heaps).
# <<< HIDE
