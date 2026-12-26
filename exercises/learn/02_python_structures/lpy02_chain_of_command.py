"""lpy02 · Chain of Command  (easy · 15 min)

Lesson: Lists: a row of numbered slots (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
The people in a company are numbered 0 to n - 1. `boss[i]` is the number of the person that person `i` reports
to. Exactly one person, the one at the top, reports to nobody: their entry is -1.

Return the chain of command of person `start` as a list: it begins with the person at the top, ends with
`start`, and every person in it is followed by the person who reports to them on the way down to `start`.

Following the bosses upwards from anyone always reaches the top (there are no loops). `boss` must not be changed.

Examples
--------
    boss = [-1, 0, 0, 1, 3]
    chain_of_command(boss, 4)   ->  [0, 1, 3, 4]     (4 reports to 3, 3 to 1, 1 to 0, and 0 is the top)
    chain_of_command(boss, 2)   ->  [0, 2]
    chain_of_command(boss, 0)   ->  [0]              (the person at the top, alone)

    chain_of_command([2, 0, -1], 1)   ->  [2, 0, 1]  (the top need not be number 0)

Constraints
-----------
1 <= len(boss) <= 10^6 and 0 <= start < len(boss). A chain can contain everyone, so it can be 10^6 long:
too deep for a recursive solution.

Aim for
-------
O(k) time for a chain of k people. Walking upwards from `start` finds the chain in the wrong order. Decide
where in your result each newly found person goes, and what that costs.
"""

from __future__ import annotations


def chain_of_command(boss: list[int], start: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
