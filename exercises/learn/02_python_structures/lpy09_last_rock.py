"""lpy09 · The Last Rock  (easy · 8 min)

Lesson: Heaps: always know the smallest (learn/02_python_structures)
Kind: complete the missing lines. The loop is given.

Problem
-------
`weights` holds the weights of some rocks (positive integers). While at least two rocks are left, take the two
heaviest and knock them together:

  * if they weigh the same, both are destroyed;
  * otherwise the lighter one is destroyed and the heavier one loses the lighter one's weight.

Return the weight of the last rock, or 0 if no rock is left.

`heapq` puts the smallest item at the root, so the heap stores every weight negated: the heaviest rock is then
at `heap[0]`.

Examples
--------
    last_rock([2, 7, 4, 1, 8, 1])  ->  1
        8 and 7 leave 1; then 4 and 2 leave 2; then 2 and 1 leave 1; then 1 and 1 destroy each other;
        one rock of weight 1 is left.
    last_rock([5, 5])              ->  0
    last_rock([10, 4])             ->  6
    last_rock([9])                 ->  9
    last_rock([])                  ->  0

Aim for
-------
O(n log n) time: at most n - 1 rounds, each with three O(log n) heap operations. O(n) extra space.

Similar: LeetCode 1046
"""

from __future__ import annotations

import heapq


def last_rock(weights: list[int]) -> int:
    heap = [-w for w in weights]  # negated: the heaviest rock becomes the smallest number
    heapq.heapify(heap)  # 1. build the heap: O(n)
    while len(heap) > 1:
        # 2. Take the smallest, twice: the two heaviest rocks. Store their real (positive) weights in
        #    `first` (the heavier one) and `second`.
        # TODO: your code here
        raise NotImplementedError
        if first != second:
            # 3. Push what arrives: the rest of the heavier rock goes back into the heap, negated.
            # TODO: your code here
            raise NotImplementedError
    return -heap[0] if heap else 0
