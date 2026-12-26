"""lcost02 · Steps of a Halving Loop Inside a Loop  (easy · 12 min)

Lesson: Counting steps (learn/01_cost)
Kind: write it yourself.

Problem
-------
This program counts its own steps:

    def program(n):
        steps = 0
        for i in range(n):
            size = n
            while size > 1:
                size = size // 2
                steps += 1
        for i in range(n):
            steps += 1
        return steps

Write `count_steps(n)` so that it returns exactly what `program(n)` returns, and is fast enough for
n = 10^12. Running the program is far too slow for that: count the steps, do not perform them. A short loop is
allowed.

Examples
--------
    count_steps(0)    ->  0
    count_steps(1)    ->  1      (the while loop never runs; the second loop adds 1)
    count_steps(8)    ->  32     (8 -> 4 -> 2 -> 1 is 3 halvings: 8 * 3, plus 8)
    count_steps(10)   ->  40     (10 -> 5 -> 2 -> 1 is 3 halvings: 10 * 3, plus 10)

Constraints
-----------
0 <= n <= 10^12.

Aim for
-------
About 40 rounds of a loop for n = 10^12, which is O(log n) time. Then say the class of `program` itself.
"""

from __future__ import annotations


def count_steps(n: int) -> int:
    # TODO: your code here
    raise NotImplementedError
