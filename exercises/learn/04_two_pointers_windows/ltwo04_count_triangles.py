"""ltwo04 · Count the Triangles  (medium · 18 min)

Lesson: Two pointers: which one moves, and why it is safe (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
`lengths` holds the lengths of some sticks, in any order. Three sticks can be laid out as a triangle when the
two shorter ones together are strictly longer than the longest one. Return how many ways there are to choose
three sticks (three different positions of the list) that form a triangle.

Sticks are told apart by their position, so equal lengths at different positions are different sticks. Do not
change `lengths`.

Examples
--------
    count_triangles([4, 2, 3, 6])      ->  2     (2, 3, 4 and 3, 4, 6)
    count_triangles([3, 3, 3, 3])      ->  4     (any three of the four sticks)
    count_triangles([1, 2, 3])         ->  0     (1 + 2 is not longer than 3)
    count_triangles([10, 1, 1, 10])    ->  2     (each 1 with the two 10s)
    count_triangles([5, 9])            ->  0     (fewer than three sticks)

Constraints
-----------
0 <= len(lengths) <= 2000. Every length is an integer of at least 1.

Aim for
-------
O(n^2) time after sorting. Trying every triple is O(n^3): about 1.3 * 10^9 triples for n = 2000.

Similar: LeetCode 611
"""

from __future__ import annotations


def count_triangles(lengths: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
