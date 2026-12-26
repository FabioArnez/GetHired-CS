"""lcost01 · Steps of Three Loops in a Row  (easy · 8 min)

Lesson: Counting steps (learn/01_cost)
Kind: complete the missing lines. Part A and the final sum are given.

Problem
-------
This program counts its own steps. It has three parts, one after the other:

    def program(n):
        steps = 0
        for i in range(n):          # part A
            steps += 1
        for i in range(n):          # part B
            for k in range(3):
                steps += 1
        for i in range(n):          # part C
            for j in range(i):
                steps += 1
        return steps

Complete `count_steps(n)` so that it returns exactly what `program(n)` returns, without running a single
loop: one formula for each part. The tests go up to n = 10^12, where running the program would never finish.

Examples
--------
    count_steps(0)    ->  0
    count_steps(1)    ->  4      (1 + 3 + 0)
    count_steps(4)    ->  22     (4 + 12 + 6)
    count_steps(10)   ->  85     (10 + 30 + 45)

Constraints
-----------
0 <= n <= 10^12.

Aim for
-------
O(1) time: three formulas and a sum. Then say the class of `program` itself: which part decides it?
"""

from __future__ import annotations


def count_steps(n: int) -> int:
    # Step 1, name n: here n is the argument itself.
    # Part A is one loop of n rounds.
    part_a = n
    # Step 3, loops inside loops multiply. Part B: n outer rounds, and the inner loop always makes 3 rounds.
    # TODO: your code here
    raise NotImplementedError
    # Step 3 again. In part C the inner loop depends on i: it makes 0 rounds, then 1, then 2, ... up to n - 1.
    # Add those up with a formula.
    # TODO: your code here
    raise NotImplementedError
    # Step 2, loops in a row add.
    return part_a + part_b + part_c
