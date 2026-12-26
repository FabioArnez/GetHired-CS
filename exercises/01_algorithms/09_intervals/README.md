# 09 · Intervals

Interval questions are about ranges `[start, end]` on a line: time slots, segments of a signal,
genomic regions, bounding boxes in 1-D. Almost every one of them is solved by **sorting, then one
linear sweep** that keeps a small amount of state (the last merged interval, the rooms in use, two
pointers). The hard part is not the algorithm but the boundary conditions.

## Recognise it

* The input is a list of pairs `[start, end]`: meetings, bookings, ranges, segments.
* **"Merge", "overlap", "free time", "insert", "intersect", "how many at once", "minimum rooms"**.
* A question about "points covered" or "maximum concurrency" over time.

## First, pin down the semantics

Ask, or state, before coding:

* **Closed or half-open?** `[1, 4]` and `[4, 5]` overlap if intervals are closed (they share the point
  4), but `[1, 4)` and `[4, 5)` do not. Merge Intervals (alg50) uses closed intervals; Meeting Rooms
  (alg52) uses half-open ones, so a room freed at 5 can host a meeting starting at 5.
* **Overlap test** for closed intervals: `a_start <= b_end and b_start <= a_end`. For half-open ones
  replace `<=` with `<`. The intersection is `[max(starts), min(ends)]` when it is non-empty.
* **Sorted input?** Already sorted and disjoint (alg51, alg53) means O(n) without sorting.
* **May I modify the input?** Sorting in place or editing inner lists changes the caller's data.

## Template 1: sort by start, then sweep

```python
def merge(intervals):
    out = []
    for s, e in sorted(intervals, key=lambda iv: iv[0]):   # sorted() leaves the input alone
        if out and s <= out[-1][1]:                          # overlaps the last merged interval
            out[-1][1] = max(out[-1][1], e)                  # max: a nested interval must not shrink it
        else:
            out.append([s, e])                               # a NEW list, never the caller's
    return out
```

Why it works: after sorting by start, an interval can only overlap the block you are building; once
an interval starts after the block ends, no later interval can reach back into it.

## Template 2: three phases on a sorted list (insert)

```python
i = 0
while i < n and intervals[i][1] < new_start:   # 1) entirely before: copy
    ...
while i < n and intervals[i][0] <= new_end:    # 2) overlapping: widen new_start / new_end
    ...
# append the widened interval, then 3) copy the rest
```

## Template 3: two pointers over two sorted lists

```python
i = j = 0
while i < len(A) and j < len(B):
    lo, hi = max(A[i][0], B[j][0]), min(A[i][1], B[j][1])
    if lo <= hi:
        out.append([lo, hi])
    if A[i][1] < B[j][1]:          # advance the one that ENDS first: it has no partners left
        i += 1
    else:
        j += 1
```

## Template 4: how many overlap at once (heap of end times, or a sweep line)

```python
import heapq
ends = []                                   # end times of the rooms in use
for s, e in sorted(intervals):
    if ends and ends[0] <= s:               # the room that frees first is free by now
        heapq.heapreplace(ends, e)
    else:
        heapq.heappush(ends, e)
rooms = len(ends)
```

Sweep-line version: turn each interval into events `(start, +1)` and `(end, -1)`, sort, and keep a
running sum; its maximum is the answer. At equal times the order of `-1` and `+1` encodes whether
touching intervals overlap (sorting the tuples puts `-1` first, which is the half-open convention).

## Common bugs

1. **Not sorting** (or sorting by end when the sweep needs starts).
2. `out[-1][1] = e` instead of `max(out[-1][1], e)`: `[1, 10], [2, 3]` becomes `[1, 3]`.
3. **Off-by-one on touching intervals**: `<` vs `<=`. Decide the semantics first, then check the
   example `[1, 4], [4, 5]` by hand.
4. **Aliasing**: `out.append(interval)` followed by `out[-1][1] = ...` edits the caller's inner list.
   Append a copy `[s, e]`.
5. **Advancing the wrong pointer** in two-list problems: advance the interval that ends first.
6. **Releasing only one room** in the sweep version when several meetings ended before a new start.
7. Forgetting empty inputs: `merge([]) == []`, zero meetings need zero rooms.

## How to talk it through in an interview

1. Restate the semantics: closed or half-open, sorted or not, can I modify the input.
2. "I will sort by start, which costs O(n log n), then sweep once." Explain why a sweep suffices.
3. Say exactly what state the sweep keeps (last merged interval, heap of ends, two indices).
4. Walk through the touching and the nested case on the example before running it.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg50 | Merge Intervals | sort + sweep; nested intervals; do not alias the input |
| alg51 | Insert an Interval | O(n) on already sorted input; the three-phase loop |
| alg52 | Meeting Rooms II | maximum overlap; heap of end times or a sweep line; half-open semantics |
| alg53 | Interval List Intersections | two pointers over two sorted lists; which pointer to advance |
