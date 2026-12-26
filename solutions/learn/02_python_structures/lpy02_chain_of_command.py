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

# >>> HIDE
HINTS = [
    "Start at `start` and keep replacing the current person by `boss[person]` until you read -1. "
    "Each step reads one slot by its number, which is O(1).",
    "The walk meets the people bottom-up, but the answer is top-down. Putting each one at the front with "
    "`insert(0, person)` shifts everything already collected: O(k) per person, O(k^2) for the chain.",
    "Collect at the end with `append`, in the order the walk finds them. Reverse once after the loop.",
    "`chain = []`, then `while person != -1: chain.append(person); person = boss[person]`, then "
    "`chain.reverse()` and return `chain`.",
]
# <<< HIDE


def chain_of_command(boss: list[int], start: int) -> list[int]:
    # >>> SOLUTION
    chain: list[int] = []
    person = start
    while person != -1:
        chain.append(person)  # 1. collect at the end: O(1). insert(0, person) would shift the whole chain
        person = boss[person]  # reading a slot by its number: O(1)
    chain.reverse()  # 2. reverse once, O(k): the walk found the chain bottom-up
    return chain
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(k) time and O(k) space for a chain of k people. `boss` is only read.
# The twist: the data arrives in the opposite order to the one you must return. That is the lesson's
#   "collect at the end, reverse once". `chain.insert(0, person)` and `chain = [person] + chain` both give the
#   right answer and both are O(k^2): on a chain of 500 000 people that is the difference between a few
#   hundredths of a second and many seconds.
# `chain.reverse()` reverses in place and returns None, so `return chain.reverse()` returns None. Write the
#   two lines, or `return chain[::-1]` (a reversed copy, also O(k)).
# A recursive version (`chain_of_command(boss, boss[start]) + [start]`) copies the list at every level and
#   stops with RecursionError after about a thousand levels.
# Where this comes back: breadth-first search and dynamic programming often store "where did I come from?"
#   for every position, exactly like `boss`. The shortest path is then rebuilt by this walk: follow the
#   links back from the goal, append, and reverse once.
# <<< HIDE
