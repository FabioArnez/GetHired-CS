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


def differing_positions(a: int, b: int) -> int:
    # 1. mark the positions that differ: a switch of `diff` is on exactly where a and b disagree
    # TODO: your code here
    raise NotImplementedError
    count = 0
    while diff != 0:  # 2. one round for each switch of `diff` that is on
        # 3. switch off the lowest switch of `diff` that is on
        # TODO: your code here
        raise NotImplementedError
        count += 1
    return count
