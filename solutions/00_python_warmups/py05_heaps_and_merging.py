"""py05 · k Smallest and Merging Sorted Streams  (easy · 15 min)

Skills: heapq (nsmallest, heappush/heappop, heapreplace, merge), tuple priorities   Similar: LeetCode 973, 23
Why it matters: heaps are the standard tool for "top k", "merge k sorted things", schedulers,
beam search and Dijkstra. Python only has a MIN-heap on plain lists, and using tuples as
priorities is the idiom you are expected to know without looking it up.

Problem
-------
  * k_smallest(nums: list[int], k: int) -> list[int]
      The k smallest values in ascending order (all of them, sorted, if k >= len(nums)).
  * k_closest(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]
      The k points closest to the origin (Euclidean distance), ordered by distance; points at
      the same distance are ordered by (x, y) ascending.
  * merge_sorted(streams: list[list[int]]) -> list[int]
      Merge k lists, each sorted ascending, into one sorted list. Implement it with an explicit
      heap (heappush / heappop), then compare with heapq.merge.
  * k_largest_stream(stream: Iterable[int], k: int) -> list[int]
      Read `stream` once (it may be a generator) keeping at most k values in memory; return the
      k largest values seen, in descending order.

Examples
--------
    k_smallest([5, 1, 4, 1, 3], 3)                     ->  [1, 1, 3]
    k_closest([(3, 4), (1, -1), (-1, 1), (0, 2)], 2)   ->  [(-1, 1), (1, -1)]
    merge_sorted([[1, 4, 9], [2, 3], [], [0, 10]])     ->  [0, 1, 2, 3, 4, 9, 10]
    k_largest_stream(iter([5, 1, 9, 3, 7]), 2)         ->  [9, 7]

Constraints
-----------
0 <= k; up to 10^5 values in total.

Aim for
-------
k_smallest / k_closest: O(n log k). merge_sorted: O(N log k) for N values in k lists.
k_largest_stream: O(n log k) time and O(k) memory.
"""

from __future__ import annotations

import heapq
from collections.abc import Iterable

# >>> HIDE
HINTS = [
    "heapq.nsmallest(k, iterable, key=...) does k_smallest and k_closest in one call each. "
    "A tuple key (x*x + y*y, x, y) gives the tie-break for free.",
    "merge_sorted: push (first value, list index, element index) for every non-empty list; pop the "
    "smallest, append it, and push the next element of the same list.",
    "k_largest_stream: keep a MIN-heap of size k. heap[0] is the smallest of the k largest so far; "
    "a new value only matters if it beats heap[0] (heapq.heapreplace).",
]
# <<< HIDE


def k_smallest(nums: list[int], k: int) -> list[int]:
    # >>> SOLUTION
    return heapq.nsmallest(k, nums)  # O(n log k); already sorted ascending
    # <<< SOLUTION


def k_closest(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]:
    # >>> SOLUTION
    # Compare squared distances: same order as distances, exact integers, no sqrt.
    return heapq.nsmallest(k, points, key=lambda p: (p[0] * p[0] + p[1] * p[1], p[0], p[1]))
    # <<< SOLUTION


def merge_sorted(streams: list[list[int]]) -> list[int]:
    # >>> SOLUTION
    # Heap entries are (value, which list, position in that list). The list index breaks ties
    # between equal values, so Python never has to compare anything beyond ints.
    heap = [(s[0], i, 0) for i, s in enumerate(streams) if s]
    heapq.heapify(heap)  # O(k)
    out: list[int] = []
    while heap:
        value, i, j = heapq.heappop(heap)
        out.append(value)
        if j + 1 < len(streams[i]):
            heapq.heappush(heap, (streams[i][j + 1], i, j + 1))
    return out  # same result as list(heapq.merge(*streams))
    # <<< SOLUTION


def k_largest_stream(stream: Iterable[int], k: int) -> list[int]:
    # >>> SOLUTION
    if k <= 0:
        return []
    heap: list[int] = []  # min-heap holding the k largest values seen so far
    for x in stream:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:  # beats the weakest of the current top k
            heapq.heapreplace(heap, x)  # pop smallest + push x in one O(log k) step
    return sorted(heap, reverse=True)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# heapq cheat sheet (all on a plain list, min-heap, heap[0] is the smallest):
#   heapify(xs) O(n) | heappush O(log n) | heappop O(log n) | heap[0] peek O(1)
#   heapreplace(h, x): pop then push (x may come out next time) | heappushpop(h, x): push then pop
#   nsmallest / nlargest(k, it, key=) O(n log k) | merge(*sorted_iterables) lazy k-way merge
# Max-heap: push -x (numbers) or (-priority, item). There is no decrease-key; push a new entry
#   and skip stale ones when popped ("lazy deletion", used in Dijkstra).
# Why (value, i, j) and not (value, list)? If two values tie, Python compares the next field.
#   Comparing lists works but is slow; comparing objects without __lt__ raises TypeError.
#   A unique counter/index as the second field avoids both.
# Complexities: k_closest O(n log k) with nsmallest; sorting everything is O(n log n) and fine
#   for small n. Quickselect gives O(n) average for the unordered top k.
# k_largest_stream is the "top k of an unbounded stream" pattern: min-heap of size k for the k
#   LARGEST (counter-intuitive but key: the root is the one to evict). Also the running median
#   (two heaps) and LeetCode 703 use it.
# Pitfalls: heapq functions do not check that the list is a heap; mixing list.append with
#   heappop silently breaks the invariant. sorted(heap) is not heap order; only heap[0] is
#   guaranteed.
# Follow-ups: merge k sorted linked lists (same heap); merge k sorted files larger than RAM
#   (heapq.merge over file iterators: external sort); k-th largest element (alg heaps group).
# <<< HIDE
