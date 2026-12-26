"""lback02 · Every Way to Nest Brackets  (medium · 15 min)

Lesson: Backtracking: choose, explore, undo (learn/13_backtracking)
Kind: write it yourself.

Problem
-------
Return every string that is made of `n` opening brackets "(" and `n` closing brackets ")" and is correctly
nested. Each string appears once, and the order of the strings does not matter.

Correctly nested means: when the string is read from left to right, the number of ")" read so far is never
larger than the number of "(" read so far. For `n = 0` there is one such string, the empty one.

Examples
--------
    nestings(1)  ->  ["()"]
    nestings(2)  ->  ["(())", "()()"]
    nestings(3)  ->  ["((()))", "(()())", "(())()", "()(())", "()()()"]
    nestings(0)  ->  [""]

Constraints
-----------
0 <= n <= 9.

Aim for
-------
One path for the whole search, and no wrongly nested string is ever built: decide at every position which of
the two characters is still allowed there. Before you write, say how many levels the tree of choices has and
what a call must know to tell which choices are allowed.

Similar: LeetCode 22
"""

from __future__ import annotations


def nestings(n: int) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
