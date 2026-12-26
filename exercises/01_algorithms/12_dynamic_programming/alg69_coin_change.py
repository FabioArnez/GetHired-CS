"""alg69 · Coin Change  (medium · 25 min)

Pattern: unbounded-knapsack DP over amounts (min over choices)   Similar: LeetCode 322
Why it matters: the standard example where greedy fails and DP is required, and a clean
case of "state = the remaining quantity". Saying WHY greedy fails (with a counterexample)
before writing the DP is the interview move.

Problem
-------
`coins` lists distinct positive coin values; you have an unlimited number of each. Return
the smallest number of coins whose values add up to exactly `amount`, or -1 if no
combination does. `amount == 0` needs 0 coins.

Examples
--------
    coin_change([2, 5, 10], 17) ->  3      10 + 5 + 2
    coin_change([1, 3, 4], 6)   ->  2      3 + 3   (greedy 4 + 1 + 1 uses 3 coins)
    coin_change([4], 6)         ->  -1
    coin_change([7], 0)         ->  0

Constraints
-----------
1 <= len(coins) <= 12, 1 <= coins[i] <= 2^31 - 1 (distinct), 0 <= amount <= 10^4.

Aim for
-------
O(amount * len(coins)) time, O(amount) space, bottom-up. (The tests use amount = 10^4; a
top-down recursion can be that deep, which exceeds Python's recursion limit.)
"""

from __future__ import annotations


def coin_change(coins: list[int], amount: int) -> int:
    # TODO: your code here
    raise NotImplementedError
