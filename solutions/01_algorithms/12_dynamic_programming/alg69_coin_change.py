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
top-down recursion can be that deep, which {{exceeds Python's recursion limit :: may overflow the call stack}}.)
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Greedy (largest coin first) fails: coins [1, 3, 4], amount 6. Think about the LAST coin you add "
    "instead.",
    "fewest(a) = 1 + min(fewest(a - c) for each coin c <= a), with fewest(0) = 0. Some amounts are "
    "unreachable: give them an 'infinity' value.",
    "Fill a list best[0..amount] in increasing order of a; use amount + 1 as infinity (no answer "
    "needs more than `amount` coins, since every coin is >= 1). Return -1 if best[amount] is still "
    "infinity.",
]
# <<< HIDE


def coin_change(coins: list[int], amount: int) -> int:
    # >>> SOLUTION
    INF = amount + 1  # more coins than any real answer can use (all coins are >= 1)
    best = [0] + [INF] * amount  # best[a] = fewest coins summing to exactly a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:  # the last coin added was c
                best[a] = best[a - c] + 1
    return best[amount] if best[amount] != INF else -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The DP recipe:
#   state       best[a] = fewest coins with total exactly a
#   transition  best[a] = 1 + min over coins c <= a of best[a - c]    (c = the last coin)
#   base case   best[0] = 0; unreachable amounts stay at INF
#   order       a = 1, 2, ..., amount (every a - c is smaller, so already final)
#
# Complexity: O(amount * k) time, O(amount) space for k coins. This is PSEUDO-polynomial:
#   polynomial in the numeric value of `amount`, exponential in its number of bits. The
#   general problem is NP-hard, which is why no algorithm polynomial in log(amount) is known.
#
# Another view: BFS. Nodes are amounts 0..amount, an edge adds one coin; the answer is the
#   shortest path length from 0 to amount. Same complexity; stops early when found.
#
# Common bugs:
#   * float("inf") works too, but then `best[amount] == inf` must be turned into -1.
#   * Forgetting best[0] = 0 (then nothing is reachable) or returning INF instead of -1.
#   * Greedy: correct for "canonical" systems like 1, 2, 5, 10, ... but not in general.
#
# Follow-ups interviewers ask:
#   * Which coins?  Store last_coin[a] = the c that achieved best[a], then walk back
#     a -> a - last_coin[a] until 0.
#   * Number of combinations (LeetCode 518)?  ways[0] = 1; for c in coins: for a in
#     range(c, amount + 1): ways[a] += ways[a - c]. Coins in the OUTER loop count each multiset
#     once; amounts in the outer loop would count ordered sequences (1+2 and 2+1 separately).
#   * Each coin usable at most once?  That is 0/1 knapsack: loop amounts DOWNWARD (see alg75).
# Related: alg64 (enumerate all combinations), alg67 (ordered counting), alg75 (0/1 knapsack).
# <<< HIDE
