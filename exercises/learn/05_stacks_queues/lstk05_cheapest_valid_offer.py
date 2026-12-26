"""lstk05 · The Cheapest Offer Still Valid  (easy · 10 min)

Lesson: Queues: first come, first served, and the best of a moving window (learn/05_stacks_queues)
Kind: complete the missing lines. The loop is given.

Problem
-------
A supplier publishes one price per day, and `prices[j]` is the price of day `j`. A published price stays
valid for `k` days (`k >= 1`): on day `j` you may buy at the price of day `j` or of any of the `k - 1` days
before it. Every day you buy one unit, at the lowest price that is still valid.

Return the total that you pay over all the days.

On the first days fewer than `k` prices exist. All of them are valid.

Examples
--------
    total_cost([5, 3, 4, 6, 7, 2], 3)  ->  20
        day by day you pay 5, 3, 3, 3, 4, 2. On day 4 the valid prices are 4, 6 and 7: the 3 has expired.
    total_cost([5, 3, 4, 6, 7, 2], 1)  ->  27     (only the price of the day itself is valid)
    total_cost([4, 4, 4], 2)           ->  12
    total_cost([], 3)                  ->  0

Aim for
-------
O(n) time whatever `k` is, and O(k) extra space. Taking `min` of the last k prices every day is O(n k).
"""

from __future__ import annotations

from collections import deque


def total_cost(prices: list[int], k: int) -> int:
    window: deque[int] = deque()  # positions of the prices that can still be the lowest; prices rise front to back
    total = 0
    for j, x in enumerate(prices):
        # 1. Drop from the back what the new item beats: every position whose price is x or higher.
        # TODO: your code here
        raise NotImplementedError
        window.append(j)  # 2. the new item joins at the back
        # 3. Drop from the front what has left the window: on day j only the days j - k + 1 to j are valid.
        # TODO: your code here
        raise NotImplementedError
        # 4. Read the front: it is the position of the lowest valid price. Add that price to `total`.
        # TODO: your code here
        raise NotImplementedError
    return total
