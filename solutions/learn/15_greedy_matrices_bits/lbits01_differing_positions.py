"""lbits01 · In How Many Positions Do Two Rows Differ?  (easy · 8 min)

Lesson: Bits: numbers as rows of switches (learn/15_greedy_matrices_bits)
Kind: complete the missing lines. The loop and the counter are given.

Problem
-------
Write the whole numbers `a` and `b` in binary, one under the other, with zeros in front of the shorter one.
Return the number of positions at which the two rows differ: one has a 0 there and the other a 1.

Examples
--------
    differing_positions(0b1011, 0b0110)  ->  3     1011
                                                   0110   they differ at positions 0, 2 and 3
    differing_positions(5, 5)            ->  0
    differing_positions(0, 255)          ->  8     0000 0000 against 1111 1111
    differing_positions(1, 4)            ->  2     001 against 100

Constraints
-----------
0 <= a, b. The numbers may be larger than 64 bits: Python's integers have no fixed width.

Aim for
-------
One operator to mark the differing positions, then one round of the loop for each marked position. No
strings: do not use bin(), format() or str().
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Part 1: which operator gives a 1 exactly where the two switches are different?",
    "`diff = a ^ b`. Now the question is: how many switches are on in `diff`?",
    "Part 3: one expression switches off the lowest switch that is on and leaves the rest alone.",
    "`diff = diff & (diff - 1)`. The loop then runs once for each switch that was on.",
]
# <<< HIDE


def differing_positions(a: int, b: int) -> int:
    # 1. mark the positions that differ: a switch of `diff` is on exactly where a and b disagree
    # >>> SOLUTION
    diff = a ^ b
    # <<< SOLUTION
    count = 0
    while diff != 0:  # 2. one round for each switch of `diff` that is on
        # 3. switch off the lowest switch of `diff` that is on
        # >>> SOLUTION
        diff = diff & (diff - 1)
        # <<< SOLUTION
        count += 1
    return count


# >>> HIDE
# Notes
# -----
# Complexity: one round for each differing position, not one for each position of the numbers. For numbers
#   that fit in a machine word that is at most 64 rounds: O(1) time and space.
# The twist: the lesson counted the switches that are on in ONE number. Two numbers become that problem as
#   soon as XOR has turned "where do they differ?" into one row of switches.
# The count is called the Hamming distance of the two numbers. It measures how many single-switch errors
#   turn one into the other, which is why it appears in error-correcting codes and in comparing hashes.
# Python has shortcuts: `(a ^ b).bit_count()` since version 3.10, and `bin(a ^ b).count("1")`. Use them in
#   real code; in an interview, expect to be asked for the loop.
# Negative numbers are left out on purpose: in Python a negative number has endless ones on the left, so the
#   loop for one negative and one non-negative number would never end without cutting to a width first.
# <<< HIDE
