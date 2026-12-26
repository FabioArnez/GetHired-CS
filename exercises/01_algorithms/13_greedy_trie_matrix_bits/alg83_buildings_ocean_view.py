"""alg83 · Buildings With an Ocean View  (medium · 15 min)

Pattern: right-to-left scan with a running maximum                 Similar: LeetCode 1762
Why it matters: "compare each element with everything on one side" is O(n^2) until you notice
that only one summary of that side matters (here: its maximum). Recognizing which summary
suffices, a running max, a monotonic stack, a prefix sum, is a recurring interview skill.

Problem
-------
`heights[i]` is the height of building i in a row of buildings; the ocean lies to the right
of the last building. A building has an ocean view if every building to its right is
strictly shorter than it. Return the indices of all buildings with an ocean view, in
increasing order. (The last building always has a view; an empty row gives [].)

Examples
--------
    ocean_view([5, 1, 4, 2, 3])  ->  [0, 2, 4]
    ocean_view([4, 3, 2, 1])     ->  [0, 1, 2, 3]
    ocean_view([3, 1, 2, 6])     ->  [3]
    ocean_view([2, 2, 2])        ->  [2]          equal height blocks the view

Constraints
-----------
0 <= len(heights) <= 10^5, 1 <= heights[i] <= 10^9.

Aim for
-------
O(n) time, O(1) extra space besides the output.
"""

from __future__ import annotations


def ocean_view(heights: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
