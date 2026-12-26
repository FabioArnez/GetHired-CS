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

# >>> HIDE
HINTS = [
    "Keep one list for the pile and change it in place: `append` puts an item on top, `pop` takes the top "
    "item off. Keep a second list for the records.",
    "`pop` on an empty list raises IndexError, so test `if pile:` before you pop.",
    "If every record comes out equal to the final pile, you appended the pile itself in every round: "
    "one object, recorded many times.",
    "Record a copy: `history.append(list(pile))`. The copy is a new list that later steps cannot reach.",
]
# <<< HIDE


def record_states(steps: list[int]) -> list[list[int]]:
    # >>> SOLUTION
    pile: list[int] = []
    history: list[list[int]] = []
    for step in steps:
        if step >= 0:
            pile.append(step)  # change in place
        elif pile:
            pile.pop()  # change in place; pop on an empty list would raise IndexError
        history.append(list(pile))  # make a new one: a picture of the pile as it is now
    return history
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: the object you want to keep goes on changing. `history.append(pile)` stores a tie to the one pile
#   object in every round, so at the end all records are that same object and all show its final state:
#   record_states([5, 7, -1, 3]) would return [[5, 3], [5, 3], [5, 3], [5, 3]].
# `list(pile)`, `pile[:]` and `pile.copy()` all work. A shallow copy is enough because the items are numbers,
#   which cannot change.
# Another correct design never changes a list in place: `pile = pile + [step]` and `pile = pile[:-1]` build a new
#   list in every step, so appending `pile` itself is safe. Watch the step where nothing happens, though: the
#   name `pile` then still refers to the list of the previous record, and the two records would be one object.
# Cost: each record costs one step per item on the pile, so n steps can cost about n * n / 2 in total, and the
#   result takes that much memory. That is the price of keeping every state, and it is worth saying aloud.
# You will meet this again in the gym: a search that builds a list step by step and stores every finished
#   version must store a copy (alg62, alg63). It is the most common aliasing bug in interviews.
# <<< HIDE
