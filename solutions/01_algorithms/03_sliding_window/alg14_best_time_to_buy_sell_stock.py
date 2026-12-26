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

# >>> HIDE
HINTS = [
    "Brute force tries every (buy, sell) pair with buy < sell: O(n^2). Fix the sell day: which buy day is best?",
    "For sell day j the best buy is the minimum of prices[0..j-1]. You can keep that minimum up to date "
    "as you scan, instead of recomputing it.",
    "Keep `lowest` (cheapest price so far) and `best` (best profit so far). For each price p: "
    "lowest = min(lowest, p); best = max(best, p - lowest).",
]
# <<< HIDE


def max_profit(prices: list[int]) -> int:
    # >>> SOLUTION
    if not prices:
        return 0
    lowest = prices[0]  # cheapest price seen so far (the best day to have bought)
    best = 0  # not trading is always allowed, so the answer is never negative
    for p in prices:
        # Updating `lowest` first means we may "buy and sell on the same day" for profit 0,
        # which is harmless because best starts at 0.
        lowest = min(lowest, p)
        best = max(best, p - lowest)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space.
# Sliding-window view: the window is [day of the cheapest price so far, today]. Its left edge
#   only moves when a new, lower price appears, and then it jumps straight to today.
# Common bugs:
#   * max(prices) - min(prices): ignores time order. [2, 4, 1] would give 3, but the 1 comes last.
#   * Initialising best to -inf (or prices[1] - prices[0]) and returning a negative profit.
#   * Crashing on [] or a single day.
# Follow-ups interviewers ask:
#   * Unlimited transactions (LeetCode 122)?  Sum every positive day-to-day difference:
#     sum(max(0, b - a) for a, b in zip(prices, prices[1:])).
#   * At most k transactions (LeetCode 188)?  DP over (day, transactions left, holding?), O(nk).
#   * Cooldown or fee?  The same state-machine DP with one or two extra states.
#   * Connection to maximum subarray: the profit of buying on day i and selling on day j is the
#     sum of the daily differences in between, so this is Kadane's algorithm on the differences
#     (LeetCode 53).
# Next in this folder: alg15 (a window whose left edge moves one step at a time).
# <<< HIDE
