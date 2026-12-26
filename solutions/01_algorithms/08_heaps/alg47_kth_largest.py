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
O(n log k) time and O(k) extra space with {{heapq :: `priority_queue` :: `BinaryHeap`}}. Sorting (O(n log n)) is the baseline to
mention first; say why the heap is better when k << n.
"""

from __future__ import annotations

import heapq

# >>> HIDE
HINTS = [
    "Baseline: {{sorted(nums, reverse=True)[k - 1] :: sort in descending order and take element k - "
    "1}}. To do better, only keep the values that can still be among the k largest.",
    "Keep the k largest values seen so far in a MIN-heap. Its smallest element ({{heap[0] :: "
    "heap.top() :: heap.peek()}}) is the k-th largest so far, and it is the one a newcomer has to "
    "beat.",
    "For each x: push while the heap has fewer than k items; otherwise, if x > {{heap[0], "
    "heapq.heapreplace(heap, x). At the end return heap[0]. :: heap.top(), pop and push x. At the "
    "end return heap.top(). priority_queue is a max-heap unless you give it greater<>. :: the top, "
    "replace the top by x. At the end return the top. BinaryHeap is a max-heap: store Reverse(x).}}",
]
# <<< HIDE


def find_kth_largest(nums: list[int], k: int) -> int:
    # >>> SOLUTION
    heap: list[int] = []  # min-heap with the k largest values seen so far
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:  # x beats the weakest member of the current top k
            heapq.heapreplace(heap, x)  # pop the min and push x, in one O(log k) step
    return heap[0]  # the smallest of the k largest is the k-th largest
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log k) time, O(k) extra space. For k close to n, a min-heap of size
#   n - k + 1 over the SMALLEST values (or a max-heap) is the cheaper side.
#
# Why a MIN-heap for the LARGEST values: we must be able to evict the weakest of the current
# top k quickly, and the weakest is the minimum. (Python's heapq is min-only; for a max-heap
# push -x.)
#
# Alternatives to mention:
#   * Sort: O(n log n), one line. Fine to say first.
#   * heapq.heapify(nums) then pop n - k times: O(n + (n - k) log n). Or heapq.nlargest(k, nums)[-1],
#     which uses the same size-k heap idea internally.
#   * Quickselect: average O(n), worst O(n^2), O(1) extra space if done in place. Partition around a
#     RANDOM pivot and recurse only into the side that contains index k - 1 (in decreasing order).
#     Use a three-way partition (<, ==, >) so that many duplicates do not cause O(n^2):
#         def select(a, k):                    # k-th largest, 1-indexed
#             pivot = random.choice(a)
#             big = [x for x in a if x > pivot]; eq = a.count(pivot)
#             if k <= len(big): return select(big, k)
#             if k <= len(big) + eq: return pivot
#             return select([x for x in a if x < pivot], k - len(big) - eq)
#     (This version copies lists for clarity; the in-place Lomuto/Hoare version is O(1) space.)
#     Median-of-medians makes the worst case O(n) but is slow in practice.
#   * Values in a small range: counting sort, O(n + range).
#
# Pitfalls:
#   * Removing duplicates (set(nums)) changes the answer: the 2nd largest of [3, 3, 1] is 3.
#   * `x > heap[0]` or `x >= heap[0]`: both give the right value; the strict test skips
#     useless swaps of equal values.
#   * heapreplace pops THEN pushes (the popped value may be larger than x); heappushpop pushes
#     THEN pops. Here we only call it when x > heap[0], so both behave the same.
#
# Follow-ups interviewers like:
#   * A stream with add(x) and "current k-th largest" queries (LeetCode 703)? Keep the size-k
#     min-heap as the object's state; each add is O(log k).
#   * Top-k frequent elements (LeetCode 347)? Count with a Counter, then a size-k heap on
#     (count, value) pairs, or bucket sort by count in O(n).
#   * Distributed top-k over shards? Each shard sends its local top k; merge them with one more heap.
# Related: alg48 (top-k with a max-heap), alg49 (two heaps), alg44 (k-th smallest in a BST).
# <<< HIDE
