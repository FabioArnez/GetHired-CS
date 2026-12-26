"""alg67 · Climbing Stairs  (easy · 10 min)

Pattern: 1-D DP, "look at the last step"                         Similar: LeetCode 70
Why it matters: the hello-world of dynamic programming. It is small enough to show the whole
path (recursion -> memoisation -> bottom-up -> two variables) in a few minutes, which is
exactly what an interviewer wants to hear before a harder DP.

Problem
-------
You climb a staircase of `n` steps, one or two steps at a time. Return the number of
distinct sequences of moves that take you from the bottom (step 0) to the top (step n).
Order matters: 1+2 and 2+1 are different sequences. By convention climb_stairs(0) == 1
(there is exactly one way to climb nothing: make no move).

Examples
--------
    climb_stairs(1)  ->  1      [1]
    climb_stairs(2)  ->  2      [1,1], [2]
    climb_stairs(3)  ->  3      [1,1,1], [1,2], [2,1]
    climb_stairs(5)  ->  8

Constraints
-----------
0 <= n <= 90 (the answer for 90 has 19 digits{{; Python ints do not overflow :: }}).

Aim for
-------
O(n) time and O(1) extra space. Plain recursion is O(phi^n) and will not finish for n = 90.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Think about the LAST move: you arrive at step n either from step n - 1 or from step n - 2.",
    "So ways(n) = ways(n - 1) + ways(n - 2), with ways(0) = ways(1) = 1. Plain recursion recomputes "
    "the same ways(k) exponentially often.",
    "Loop upward from the base cases and keep only the last two values: {{prev, cur = cur, prev + "
    "cur :: next = prev + cur, prev = cur, cur = next :: (prev, cur) = (cur, prev + cur)}}.",
]
# <<< HIDE


def climb_stairs(n: int) -> int:
    # >>> SOLUTION
    prev, cur = 1, 1  # ways(0), ways(1)
    for _ in range(n - 1):  # after the k-th iteration, cur == ways(k + 1)
        prev, cur = cur, prev + cur  # ways(i) = ways(i - 1) + ways(i - 2)
    return cur  # n = 0 and n = 1 skip the loop and return 1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The DP recipe on this problem (the group README walks through it in detail):
#   state       ways(i) = number of move sequences from step 0 to step i
#   transition  ways(i) = ways(i - 1) + ways(i - 2)      (the last move was a 1 or a 2)
#   base cases  ways(0) = 1, ways(1) = 1
#   order       increasing i; answer ways(n)
# It is the Fibonacci sequence shifted by one: ways(n) = F(n + 1).
#
# Complexity: O(n) time, O(1) space. Plain recursion makes about phi^n calls (phi ~ 1.618):
#   for n = 90 that is ~10^18. @functools.cache on the recursive version gives O(n) time but
#   O(n) stack depth: Python's default recursion limit (~1000) breaks it for n in the thousands.
#
# Follow-ups interviewers ask:
#   * Steps from a set S (e.g. {1, 3, 5})?  ways(i) = sum(ways(i - s) for s in S if s <= i).
#     This counts ORDERED sequences; counting unordered multisets is coin change "ways", where
#     the loop order flips (see the notes of alg64 and alg69).
#   * Minimum cost to reach the top, cost[i] paid when you land on step i (LeetCode 746)?
#     Same recurrence with min(...) + cost instead of a sum.
#   * n up to 10^18 modulo a prime?  Matrix power: [[1, 1], [1, 0]]^n in O(log n)
#     multiplications (fast exponentiation by squaring).
#   * Closed form?  Binet's formula with phi^n / sqrt(5); floating point breaks it past n ~ 70.
# Related: alg68 (house robber, the same two-variable roll), alg69 (coin change), alg91 (decode
# ways: the same recurrence with validity checks).
# <<< HIDE
