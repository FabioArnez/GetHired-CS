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

# >>> HIDE
HINTS = [
    "Process meetings in order of start time. When a meeting starts, which of the rooms in use "
    "is the best candidate to reuse?",
    "The room whose meeting ends EARLIEST. Keep the end times of the rooms in use in a min-heap; "
    "if the smallest end time is <= the new start, that room is free.",
    "{{for s, e in sorted(intervals): if heap and heap[0] <= s: heapreplace(heap, e) else: "
    "heappush(heap, e). The answer is len(heap). :: sort; for each [s, e]: if the heap is not empty "
    "and its smallest end is <= s, pop it; then push e. The answer is the size of the heap.}} "
    "(Sweep-line alternative: sort starts and ends separately and walk them with two pointers.)",
]
# <<< HIDE


def min_meeting_rooms(intervals: list[list[int]]) -> int:
    # >>> SOLUTION
    ends: list[int] = []  # min-heap: end times of the rooms in use, earliest first
    for start, end in sorted(intervals):  # meetings in order of start time
        if ends and ends[0] <= start:  # <=: a room freed at time t can host a meeting starting at t
            heapq.heapreplace(ends, end)  # reuse the room that frees up first
        else:
            heapq.heappush(ends, end)  # every room is busy: open a new one
    # Rooms are never closed, only reused, so the heap size is the number of rooms ever needed.
    return len(ends)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) time (sort + n heap operations), O(n) space.
#
# Why reusing the earliest-ending room is optimal: if ANY room is free at time `start`, the one
# with the smallest end time is free. And the heap size equals the maximum number of meetings
# that are simultaneously in progress, which is a lower bound for any schedule.
#
# Sweep-line alternative (same complexity, no heap):
#     starts = sorted(s for s, _ in intervals); ends = sorted(e for _, e in intervals)
#     rooms = best = j = 0
#     for s in starts:
#         while ends[j] <= s:   # meetings that ended by time s free their rooms first
#             rooms -= 1; j += 1
#         rooms += 1; best = max(best, rooms)
#   Or events (+1 at start, -1 at end) sorted so that at equal times the -1 comes first:
#   sorted([(s, 1) for s, _ in iv] + [(e, -1) for _, e in iv]) does exactly that, since -1 < 1.
#
# Pitfalls:
#   * Tie order: with [1, 5], [5, 8], processing the start at 5 before the end at 5 counts two
#     rooms. Decide the semantics (here half-open) and encode it in < vs <=, or in the event order.
#   * Checking only the most recently used room instead of the one that ends earliest.
#   * Popping only one room per meeting is correct for the heap version (we reuse at most one room),
#     but the sweep version must release ALL rooms that ended (the while loop).
#
# Follow-ups interviewers like:
#   * Can one person attend all meetings (LeetCode 252)? Sort and check consecutive pairs overlap.
#   * Which room does each meeting get, with the lowest-numbered free room (LeetCode 2402)? Two heaps:
#     free room ids, and (end, room) for busy rooms.
#   * Car pooling / capacity over time (LeetCode 1094)? The same +/- events with weights, or a
#     difference array when times are small integers.
# Related: alg50 (merge), alg53 (intersections), alg47 (heap basics).
# <<< HIDE
