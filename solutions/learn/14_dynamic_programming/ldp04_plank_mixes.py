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

# >>> HIDE
HINTS = [
    "The thing that is used up is the length of path. Let ways[c] be the number of mixes that cover a path "
    "of length exactly c with the plank lengths handled so far. What is ways[0], and what are the other "
    "cells before any plank length is handled?",
    "The order of the planks must not count. Put the plank lengths in the outer loop: a mix is then built one "
    "plank length after the other, and 1 + 3 can never be reached a second time as 3 + 1.",
    "A plank length may be used again and again, so the inner loop walks the amounts upwards, from the plank "
    "length to n. The combining step for counting is a sum.",
    "ways = [1] + [0] * n; for every plank length p: for c in range(p, n + 1): ways[c] += ways[c - p].",
]
# <<< HIDE


def count_mixes(lengths: list[int], n: int) -> int:
    # >>> SOLUTION
    ways = [0] * (n + 1)  # ways[c]: mixes of the plank lengths handled so far that cover exactly c
    ways[0] = 1  # the empty path: one mix, no planks
    for plank in lengths:  # plank lengths outside: a mix is built one length after the other
        for c in range(plank, n + 1):  # upwards: ways[c - plank] may already contain this length
            ways[c] += ways[c - plank]  # leave it out (the count so far) or lay one more of them
    return ways[n]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(len(lengths) * n) time, O(n) space.
# Three decisions, as in the lesson:
#   what the row starts with: 1 for length 0 and 0 elsewhere, because the path must be covered exactly;
#   the direction: upwards, because a plank length may be used any number of times;
#   which loop is outside: the plank lengths, because the order of the planks does not count.
# Swap the loops (lengths 1 to n outside, plank lengths inside) and you count laying orders instead:
#   count for [1, 3, 4] and n = 5 becomes 6, not 3. That was the garden path of the lesson before.
# The table is fast only while n is small: its cost grows with the number n itself.
# Follow-up: "and if each plank length may be used at most once?" Walk the amounts downwards.
# <<< HIDE
