"""alg47 · k-th Largest Element  (medium · 20 min)

Pattern: top-k with a size-k min-heap                           Similar: LeetCode 215
Why it matters: "keep the k best of a stream" is everywhere in ML engineering: top-k
logits for sampling, nearest neighbours, the hardest negatives in a batch, the k most
uncertain samples for active learning. Interviewers expect the O(n log k) heap and a
sentence about quickselect.

Problem
-------
Implement `find_kth_largest(nums: list[int], k: int) -> int`: the value that would sit at
position k (1-indexed) if nums were sorted in DECREASING order. Duplicates count
separately: in [3, 3, 1] the 1st and 2nd largest are both 3.

Examples
--------
    find_kth_largest([3, 2, 1, 5, 6, 4], 2)           ->  5
    find_kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4)  ->  4
    find_kth_largest([7], 1)                          ->  7

Constraints
-----------
1 <= k <= len(nums) <= 10^5; values fit in a 64-bit int (negatives allowed).

Aim for
-------
O(n log k) time and O(k) extra space with heapq. Sorting (O(n log n)) is the baseline to
mention first; say why the heap is better when k << n.
"""

from __future__ import annotations

import heapq


def find_kth_largest(nums: list[int], k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
