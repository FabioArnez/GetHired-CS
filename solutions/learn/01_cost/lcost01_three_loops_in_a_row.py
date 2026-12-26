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

# >>> HIDE
HINTS = [
    "Part B: the inner loop does not depend on n. How many rounds does it make for each of the n outer rounds?",
    "Part B is `3 * n`. For part C, write down the inner rounds for n = 4: they are 0, 1, 2 and 3, which add up to 6.",
    "0 + 1 + ... + (n - 1) is n * (n - 1) / 2: each of the n values paired with each of the n - 1 others, "
    "which counts every pair twice.",
    "Write `n * (n - 1) // 2` with `//`, not `/`. With `/` the result is a float, and a float is no longer exact "
    "for n = 10^12.",
]
# <<< HIDE


def count_steps(n: int) -> int:
    # Step 1, name n: here n is the argument itself.
    # Part A is one loop of n rounds.
    part_a = n
    # Step 3, loops inside loops multiply. Part B: n outer rounds, and the inner loop always makes 3 rounds.
    # >>> SOLUTION
    part_b = 3 * n
    # <<< SOLUTION
    # Step 3 again. In part C the inner loop depends on i: it makes 0 rounds, then 1, then 2, ... up to n - 1.
    # Add those up with a formula.
    # >>> SOLUTION
    part_c = n * (n - 1) // 2
    # <<< SOLUTION
    # Step 2, loops in a row add.
    return part_a + part_b + part_c


# >>> HIDE
# Notes
# -----
# Complexity of count_steps: O(1). Complexity of `program`: O(n^2).
# Step 6, keep the largest term: the total is n^2/2 + 3.5n. At n = 1,000,000 part C is about 5 * 10^11 steps and
#   parts A and B together are 4 * 10^6, so part C decides the class and the rest disappears.
# The twist in part B: a nested loop is not automatically quadratic. The inner loop makes 3 rounds whatever n
#   is, so the part costs 3n and is linear.
# The twist in part C: when the inner loop depends on the outer one you add the inner rounds instead of
#   multiplying n by n. 0 + 1 + ... + (n - 1) = n(n - 1)/2: about half of n^2, and still O(n^2).
# Why `//`: n * (n - 1) is always even, so the division is exact, and `//` keeps the result an int. Python ints
#   have no upper limit; floats hold about 16 digits, and the answer for n = 10^12 has 24.
# <<< HIDE
