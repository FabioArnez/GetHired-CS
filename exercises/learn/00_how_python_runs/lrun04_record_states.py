"""lrun04 · Record the State After Every Step  (easy · 15 min)

Lesson: Change it, or make a new one? (learn/00_how_python_runs)
Kind: write it yourself.

Problem
-------
A pile starts empty. Each number in `steps` is one step, and the steps are taken in order:

  * a number that is zero or positive is put on top of the pile;
  * a negative number takes the top item off the pile. If the pile is empty, nothing happens.

After every step, record what the pile looks like at that moment, as a list from bottom to top. Return the
list of these records: one record per step, in order.

Every record must be a list object of its own, so that the caller can change one record without changing any
other. Do not change `steps`.

Examples
--------
    record_states([5, 7, -1, 3])   ->  [[5], [5, 7], [5], [5, 3]]
    record_states([-1, 4])         ->  [[], [4]]
    record_states([2, -1, -1])     ->  [[2], [], []]
    record_states([])              ->  []

Constraints
-----------
0 <= len(steps) <= 1000.

Aim for
-------
One loop. Ask yourself what exactly goes into the result in each round: the pile, or a picture of the pile.
"""

from __future__ import annotations


def record_states(steps: list[int]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
