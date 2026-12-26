"""ldp04 · Plank Mixes for a Path  (medium · 15 min)

Lesson: A table over amounts: take it or leave it (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
A garden path of length `n` is to be covered exactly with planks laid end to end. `lengths` lists the plank
lengths that the shop sells, all different whole numbers of at least 1, and there is an unlimited supply of
each. Return the number of different *mixes* of planks that cover the path.

A mix says only how many planks of each length are used. The order in which they are laid does not count, so
1 + 3 and 3 + 1 are the same mix. A path of length 0 has one mix: no planks.

Examples
--------
    count_mixes([1, 3, 4], 5)   ->  3    five 1s; two 1s and a 3; a 1 and a 4
    count_mixes([1, 3, 4], 7)   ->  5    seven 1s; four 1s and a 3; 1 + 3 + 3; three 1s and a 4; 3 + 4
    count_mixes([2, 5], 7)      ->  1    2 + 5
    count_mixes([2, 4], 7)      ->  0    even lengths never add up to 7
    count_mixes([3], 0)         ->  1

Constraints
-----------
1 <= len(lengths) <= 30, 1 <= lengths[i] <= 1000 and all different, 0 <= n <= 5000.

Aim for
-------
O(len(lengths) * n) time and O(n) extra space: one row over the lengths 0 to n.

Similar: LeetCode 518
"""

from __future__ import annotations


def count_mixes(lengths: list[int], n: int) -> int:
    # TODO: your code here
    raise NotImplementedError
