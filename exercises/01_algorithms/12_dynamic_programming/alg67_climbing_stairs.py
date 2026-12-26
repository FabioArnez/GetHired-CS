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
0 <= n <= 90 (the answer for 90 has 19 digits; Python ints do not overflow).

Aim for
-------
O(n) time and O(1) extra space. Plain recursion is O(phi^n) and will not finish for n = 90.
"""

from __future__ import annotations


def climb_stairs(n: int) -> int:
    # TODO: your code here
    raise NotImplementedError
