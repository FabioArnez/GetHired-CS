"""lwin04 · Shortest Stretch With k Different Values  (medium · 18 min)

Lesson: A window that grows and shrinks (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
Return the length of the shortest stretch of consecutive values of `nums` that contains at least `k`
different values (`k >= 1`). Return 0 if no stretch does, which happens when the whole list holds fewer than
`k` different values.

Examples
--------
    shortest_k_different([1, 1, 2, 1, 3, 3], 3)   ->  3     (2, 1, 3)
    shortest_k_different([1, 1, 2, 1, 3, 3], 2)   ->  2     (1, 2)
    shortest_k_different([1, 2, 2, 2, 3], 3)      ->  5     (the only 1 and the only 3 sit at the two ends)
    shortest_k_different([5, 5, 5], 1)            ->  1
    shortest_k_different([5, 5, 5], 2)            ->  0     (only one value occurs)
    shortest_k_different([], 1)                   ->  0

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= k <= 10^5. Values are integers.

Aim for
-------
O(n) time: each position enters the window once and leaves it at most once. O(n) extra space at most, for
the counts of the values in the window.
"""

from __future__ import annotations


def shortest_k_different(nums: list[int], k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
