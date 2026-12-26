"""alg12 · Container With Most Water  (medium · 20 min)

Pattern: opposite-end two pointers; always move the shorter side        Similar: LeetCode 11
Why it matters: the code is five lines; the interview is about the proof. "Why is it safe to
discard the shorter line?" is an exchange argument, the same style of reasoning used for
greedy algorithms. Being able to state it crisply is a strong signal.

Problem
-------
heights[i] is the height of a vertical line at x = i. Choosing two lines i < j forms a
container holding (j - i) * min(heights[i], heights[j]) units of water. Return the maximum
over all pairs i < j.

Examples
--------
    max_area([2, 5, 1, 3, 4])   ->  12     (lines 1 and 4: width 3, height min(5, 4) = 4)
    max_area([4, 4])            ->  4
    max_area([1, 2, 3, 4, 5])   ->  6      (lines 1 and 4, or 2 and 4)
    max_area([0, 0, 0])         ->  0

Constraints
-----------
2 <= len(heights) <= 10^5, 0 <= heights[i] <= 10^4.

Aim for
-------
O(n) time, O(1) space. Explain why moving the taller pointer can never help.
"""

from __future__ import annotations


def max_area(heights: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
