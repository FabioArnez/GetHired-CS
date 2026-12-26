"""alg14 · Best Time to Buy and Sell Stock  (easy · 15 min)

Pattern: one pass with a running minimum (the window's left edge jumps)      Similar: LeetCode 121
Why it matters: the gentlest "carry the best-so-far state" problem. The interviewer wants to hear
the O(n^2) pair loop first, then the observation that one number (the cheapest earlier price)
is all the past you need. The same move reappears in Kadane's algorithm and in streaming metrics.

Problem
-------
`prices[i]` is the price of one share on day i. You may buy one share on some day and sell it on
a strictly later day (a single transaction). Return the largest profit you can make. If no
transaction makes money, return 0 (you are allowed not to trade).

Examples
--------
    max_profit([7, 1, 5, 3, 6, 4])  ->  5      buy at 1 (day 1), sell at 6 (day 4)
    max_profit([7, 6, 4, 3, 1])     ->  0      prices only fall: do not trade
    max_profit([2, 4, 1])           ->  2      buy at 2, sell at 4; the later 1 has no later sale

Constraints
-----------
0 <= len(prices) <= 10^5, 0 <= prices[i] <= 10^4. An empty or one-day list gives 0.

Aim for
-------
O(n) time, O(1) extra space, one pass.
"""

from __future__ import annotations


def max_profit(prices: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
