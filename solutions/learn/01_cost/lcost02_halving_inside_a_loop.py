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

# >>> HIDE
HINTS = [
    "Look at the while loop on its own first. Does the number of rounds it makes depend on `i`?",
    "It starts again from `size = n` for every `i`, so it makes the same number of rounds each time. Count those "
    "rounds once, with the same small loop: for n = 10^12 that is only about 40 rounds.",
    "Loops inside loops multiply: the first part is n times the number of halvings. Loops in a row add: the "
    "second part adds n.",
    "`halvings = 0`, `size = n`, then `while size > 1: size //= 2; halvings += 1`, "
    "and at the end `return n * halvings + n`.",
]
# <<< HIDE


def count_steps(n: int) -> int:
    # >>> SOLUTION
    # Halving is log n: count the rounds of the while loop once. It starts from n for every i,
    # so the count is the same in each of the n outer rounds.
    halvings = 0
    size = n
    while size > 1:
        size //= 2
        halvings += 1
    # Loops inside loops multiply (n * halvings); loops in a row add (+ n).
    return n * halvings + n
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity of count_steps: O(log n) time. Complexity of `program`: O(n log n).
#   The total is n * log2(n) + n with the logarithm rounded down, and n log n is the largest term.
# The twist: neither loop of the nest can be run n times when n = 10^12, but the inner one never needs to be.
#   It does not depend on `i`, so you run it once (about 40 rounds) and multiply.
#   Compare lcost01, part C: there the inner loop did depend on the outer one, and you had to add up a sum.
# The number of halvings of n, rounded down, is the whole part of log2(n). For n >= 1, Python has it as
#   `n.bit_length() - 1`.
# Do not use `int(math.log2(n))` for an exact count: floats round. For n = 2**49 - 1 it gives 49, and the loop
#   gives 48. Whole-number loops and whole-number arithmetic stay exact.
# n = 0 and n = 1: the while loop never runs, so the answers are 0 and 1. The formula covers both.
# <<< HIDE
