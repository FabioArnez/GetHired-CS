"""alg48 · k Closest Points to the Origin  (medium · 20 min)

Pattern: top-k smallest with a size-k max-heap (negated keys)    Similar: LeetCode 973
Why it matters: k-nearest-neighbour retrieval in miniature (embedding search, kNN-based
OoD scores, prototype methods). It also checks two habits: compare squared distances (no
sqrt, exact integers) and {{simulate a max-heap with Python's min-heap :: know which way round the library's heap is}}.

Problem
-------
Implement `k_closest(points: list[list[int]], k: int) -> list[list[int]]`: the k points
[x, y] with the smallest Euclidean distance to the origin (0, 0). Return them in ANY
order, as [x, y] pairs taken from the input. If several points tie at the boundary
distance, any of them may be chosen. Points may repeat; each copy counts separately.

Examples
--------
    k_closest([[1, 3], [-2, 2]], 1)           ->  [[-2, 2]]
    k_closest([[3, 3], [5, -1], [-2, 4]], 2)  ->  [[3, 3], [-2, 4]]      (any order)

Constraints
-----------
1 <= k <= len(points) <= 10^4; -10^4 <= x, y <= 10^4.

Aim for
-------
O(n log k) time, O(k) extra space. Sorting all points (O(n log n)) is the baseline.
"""

from __future__ import annotations

import heapq

# >>> HIDE
HINTS = [
    "Distances only need to be COMPARED: x*x + y*y orders points exactly like the true distance, "
    "with no square root and no floating-point error.",
    "Keep the k closest points seen so far. A newcomer must beat the FARTHEST of them, so you "
    "need quick access to the maximum: a max-heap of size k.",
    "{{heapq is a min-heap: push (-d, i). If len(heap) < k push; elif d < -heap[0][0], heapreplace. "
    "Return [points[i] for _, i in heap]. :: priority_queue is a max-heap already: push pair{d, i}, "
    "and pop when it holds more than k entries. Then collect points[i] for the entries that are "
    "left. :: BinaryHeap is a max-heap already: push (d, i), and pop when it holds more than k "
    "entries. Then collect points[i] for the entries that are left.}}",
]
# <<< HIDE


def k_closest(points: list[list[int]], k: int) -> list[list[int]]:
    # >>> SOLUTION
    heap: list[tuple[int, int]] = []  # (-squared distance, index): a max-heap on distance
    for i, (x, y) in enumerate(points):
        d = x * x + y * y  # same order as the true distance, exact in integers
        if len(heap) < k:
            heapq.heappush(heap, (-d, i))
        elif d < -heap[0][0]:  # closer than the farthest point we are keeping
            heapq.heapreplace(heap, (-d, i))
    # The index breaks ties inside the tuples, so heapq never has to compare two points.
    return [points[i] for _, i in heap]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log k) time, O(k) extra space.
#
# Pitfalls:
#   * math.sqrt / math.hypot: unnecessary, slower, and floats can mis-order near-ties.
#   * Pushing (-d, point) works in Python (lists compare element-wise) but compares points on
#     distance ties for nothing; pushing (-d, i) is cheaper and works for any payload,
#     including objects that do not support < (a classic TypeError with heapq).
#   * Min-heap of ALL points then k pops: O(n + k log n) with heapify. Also fine; mention it.
#
# Alternatives:
#   * sorted(points, key=lambda p: p[0]**2 + p[1]**2)[:k] or heapq.nsmallest(k, points, key=...):
#     one line each; nsmallest uses the same size-k heap internally.
#   * Quickselect on the distances: average O(n), then return the first k (see alg47 Notes).
#
# Follow-ups interviewers like:
#   * Points arrive as a stream, answer "k closest so far" at any time? Keep this heap as state.
#   * Millions of points and many queries (the ML version)? A k-d tree / ball tree for low
#     dimensions; for embeddings, approximate nearest neighbours (IVF, HNSW, product quantisation,
#     e.g. FAISS). Exact search on a GPU is a single matrix multiply plus top-k.
#   * Distance to an arbitrary query point q? Same code with (x - qx)^2 + (y - qy)^2.
# Related: alg47 (min-heap for the k LARGEST), alg49 (two heaps).
# <<< HIDE
