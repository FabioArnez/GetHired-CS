# 08 · Heaps

A heap (priority queue) gives you the smallest element in O(1) and lets you insert or remove it in
O(log n). You reach for one whenever a question needs **"the best few so far"** or **"the next
smallest, repeatedly"** while the data keeps changing: top-k, running medians, merging sorted
streams, scheduling, Dijkstra.

## Recognize it

* **"k largest / k smallest / k closest / k most frequent"**, especially with k much smaller than n.
* **A stream**: numbers arrive one at a time and you must answer after each one.
* **"Repeatedly take the smallest (or earliest, or cheapest)"**: merging k sorted lists, meeting
  rooms (alg52), task scheduling, Dijkstra (alg59).
* A median, or any quantile, of data that keeps changing.

If you only need the k-th element once and may reorder the array, quickselect (average O(n)) is the
alternative to mention. If you need everything sorted, just sort.

## Python's heapq in one screen

`heapq` works on a plain list and is a **min-heap** only: `heap[0]` is the smallest element.

```python
import heapq

heap = []
heapq.heappush(heap, x)          # O(log n)
smallest = heap[0]               # O(1) peek
smallest = heapq.heappop(heap)   # O(log n)
heapq.heapify(items)             # O(n), in place: turn a list into a heap
heapq.heapreplace(heap, x)       # pop the smallest, THEN push x (one O(log n) step)
heapq.heappushpop(heap, x)       # push x, THEN pop the smallest (returns x if x is smallest)
heapq.nlargest(k, items)         # size-k heap internally: O(n log k)
heapq.nsmallest(k, items, key=f)
```

* **Max-heap**: push `-x` and negate what you pop.
* **Tuples** compare element by element: push `(priority, tie_breaker, item)`. Add an index or a
  counter as the tie-breaker, so heapq never compares two items that do not support `<` (a classic
  `TypeError` with dicts or custom objects).
* The list is **not sorted**, only heap-ordered: `heap[1]` is not the second smallest.

## Pattern 1: top-k with a size-k heap

To keep the k LARGEST values, use a MIN-heap of size k: its root is the weakest member of the current
top k, which is exactly the one a newcomer has to beat.

```python
def k_largest(nums, k):
    heap = []                                   # min-heap with the k largest so far
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:                       # beats the weakest of the top k
            heapq.heapreplace(heap, x)
    return heap                                 # heap[0] is the k-th largest
```

O(n log k) time, O(k) space, works on a stream. For the k SMALLEST (or k closest, alg48), mirror it:
a max-heap of size k, i.e. push `(-key, index)`.

## Pattern 2: two heaps around a split point

To track a median, keep the lower half in a max-heap and the upper half in a min-heap, so the two
middle values are the two roots:

```python
low, high = [], []                              # low: max-heap (negated), high: min-heap

def add(x):
    heapq.heappush(high, -heapq.heappushpop(low, -x))   # route through low: keeps low <= high
    if len(high) > len(low):                             # keep len(low) == len(high) (+1)
        heapq.heappush(low, -heapq.heappop(high))

def median():
    if len(low) > len(high):
        return float(-low[0])
    return (-low[0] + high[0]) / 2
```

Two invariants to state out loud: **order** (every value in `low` <= every value in `high`) and
**size** (`len(low)` is `len(high)` or one more). Change the target sizes to track any quantile.

## Pattern 3: a heap as the "what happens next" queue

Push events or candidates keyed by time or cost and always process the smallest next. Meeting Rooms
(alg52) keeps a heap of end times; Dijkstra (alg59) keeps a heap of tentative distances. Since heapq
has no decrease-key, push a new entry and **skip stale entries when they are popped**.

## Common bugs

1. Forgetting that heapq is a min-heap, or negating on the way in but not on the way out.
2. Using a max-heap for "k largest" (you then have to pop n - k times) instead of a size-k min-heap.
3. Pushing items that cannot be compared on ties: `(dist, point_dict)` raises `TypeError` when two
   distances are equal. Add an index as the second tuple element.
4. Treating the heap list as sorted (`heap[-1]` is NOT the maximum).
5. `heapreplace` vs `heappushpop`: the first always pops the old minimum, even if x is smaller.
6. State kept at class level (`low = []` in the class body) is shared by every instance.
7. Integer division for an average: `(a + b) // 2` turns 2.5 into 2.

## How to talk it through in an interview

1. Give the sort-based baseline and its cost (O(n log n)); then say what you only need to keep.
2. Name the heap: min or max, what the key is, how large it gets.
3. State the invariant the heap maintains (top k so far; low half / high half).
4. Give O(n log k) or O(log n) per operation, and mention quickselect or a sorted list as alternatives.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg47 | k-th Largest Element | the size-k min-heap; quickselect as the follow-up |
| alg48 | k Closest Points to the Origin | max-heap by negation; squared distances; tie-breaking indices |
| alg49 | Median of a Data Stream | two heaps and two invariants, in a class |

The heap also appears in alg52 (Meeting Rooms II) and alg59 (Network Delay Time).
