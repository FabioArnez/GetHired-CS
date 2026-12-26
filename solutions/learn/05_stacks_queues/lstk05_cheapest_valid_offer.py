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

# >>> HIDE
HINTS = [
    "Step 1: which waiting prices can never be the lowest again once today's price x has arrived? Those that "
    "are x or higher: x is no higher than they are, and it stays valid for longer.",
    "Step 1 is `while window and prices[window[-1]] >= x: window.pop()`. It works at the back of the deque.",
    "Step 3: on day j the valid days are j - k + 1 to j. The front has expired if its position is `<= j - k`. "
    "One `if` is enough, because only one day expires per day: `if window[0] <= j - k: window.popleft()`.",
    "Step 4: the front is the position of the lowest valid price: `total += prices[window[0]]`.",
]
# <<< HIDE


def total_cost(prices: list[int], k: int) -> int:
    window: deque[int] = deque()  # positions of the prices that can still be the lowest; prices rise front to back
    total = 0
    for j, x in enumerate(prices):
        # 1. Drop from the back what the new item beats: every position whose price is x or higher.
        # >>> SOLUTION
        while window and prices[window[-1]] >= x:
            window.pop()
        # <<< SOLUTION
        window.append(j)  # 2. the new item joins at the back
        # 3. Drop from the front what has left the window: on day j only the days j - k + 1 to j are valid.
        # >>> SOLUTION
        if window[0] <= j - k:
            window.popleft()
        # <<< SOLUTION
        # 4. Read the front: it is the position of the lowest valid price. Add that price to `total`.
        # >>> SOLUTION
        total += prices[window[0]]
        # <<< SOLUTION
    return total


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. Each position is appended once and removed at most once, from the back or from the
#   front, so there are at most 2n deque operations over the whole pass. O(k) space.
# The twist, compared with the lesson's example: the window is not full on the first days, and nothing in the
#   code has to change for that. The test in step 3 is false until a position really is k days old, and the
#   front is the lowest of however many prices there are.
# Why positions: step 3 has to know how old the front is. A deque of prices could not tell.
# Why `>=` in step 1: of two equal prices the later one stays valid for longer, so the earlier one is never
#   needed. With `>` the answers are the same and the deque is a little longer.
# Why step 3 can come after step 2: the position appended in step 2 is never too old, so the deque is not empty
#   when its front is read.
# The slow way: `min(prices[max(0, j - k + 1) : j + 1])` for every day. It is right, and O(n k).
# <<< HIDE
