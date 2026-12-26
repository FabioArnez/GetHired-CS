"""alg52 · Meeting Rooms II  (medium · 25 min)

Pattern: sort by start + min-heap of end times (or a sweep line)   Similar: LeetCode 253
Why it matters: "maximum number of overlapping intervals" is resource allocation: GPUs
for jobs, rooms for meetings, KV-cache slots for concurrent requests, drones in an
airspace sector. Both standard answers (heap, sweep line) are worth knowing.

Problem
-------
Implement `min_meeting_rooms(intervals: list[list[int]]) -> int`. Each meeting
[start, end] occupies a room from time `start` up to, but not including, time `end`
(half-open [start, end), with start < end). Return the minimum number of rooms needed so
that no two meetings in the same room overlap.

A room is free again at the moment its meeting ends: [1, 5] and [5, 8] can share ONE room.
No meetings (empty list) need 0 rooms.

Examples
--------
    min_meeting_rooms([[0, 30], [5, 10], [15, 20]])  ->  2
    min_meeting_rooms([[7, 10], [2, 4]])             ->  1
    min_meeting_rooms([[1, 5], [5, 8]])              ->  1
    min_meeting_rooms([])                            ->  0

Constraints
-----------
0 <= len(intervals) <= 10^5; 0 <= start < end <= 10^9.

Aim for
-------
O(n log n) time, O(n) extra space.
"""

from __future__ import annotations

import heapq


def min_meeting_rooms(intervals: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
