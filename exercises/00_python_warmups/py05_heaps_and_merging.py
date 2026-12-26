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


def k_smallest(nums: list[int], k: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError


def k_closest(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]:
    # TODO: your code here
    raise NotImplementedError


def merge_sorted(streams: list[list[int]]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError


def k_largest_stream(stream: Iterable[int], k: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
