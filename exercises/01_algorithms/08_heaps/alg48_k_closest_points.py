"""alg48 · k Closest Points to the Origin  (medium · 20 min)

Pattern: top-k smallest with a size-k max-heap (negated keys)    Similar: LeetCode 973
Why it matters: k-nearest-neighbour retrieval in miniature (embedding search, kNN-based
OoD scores, prototype methods). It also checks two habits: compare squared distances (no
sqrt, exact integers) and simulate a max-heap with Python's min-heap.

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


def k_closest(points: list[list[int]], k: int) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
