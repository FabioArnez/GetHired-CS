"""lback03 · Dice That Add Up  (easy · 10 min)

Lesson: Backtracking with pruning, and on a grid (learn/13_backtracking)
Kind: complete the missing lines. The search is given, without its two checks.

Problem
-------
`k` dice are rolled one after the other. Return every sequence of `k` faces, each from 1 to 6, that adds up to
`total`. Each sequence is a list, and the order of the rolls counts: [1, 3] and [3, 1] are two sequences. The
sequences may be returned in any order.

The search must check before it goes down: a face is chosen only if the dice that are still to be rolled can
make up exactly what is missing then.

Examples
--------
    dice_rolls(2, 4)    ->  [[1, 3], [2, 2], [3, 1]]
    dice_rolls(3, 4)    ->  [[1, 1, 2], [1, 2, 1], [2, 1, 1]]
    dice_rolls(2, 12)   ->  [[6, 6]]
    dice_rolls(2, 13)   ->  []
    dice_rolls(0, 0)    ->  [[]]      (no dice add up to 0, in one way)
    dice_rolls(0, 5)    ->  []

Constraints
-----------
0 <= k <= 12, 0 <= total <= 100. When k is above 6, the tests choose `total` so that the answer is short.

Aim for
-------
No call for a path that cannot be completed. `dice_rolls(12, 12)` has one result and `dice_rolls(12, 72)` has
one result: neither may try anything like the 6^12 sequences of twelve dice.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "After this die shows `face`, the other `rest` dice must add up to `left - face`. What is the smallest "
    "total that `rest` dice can show, and what is the largest?",
    "`rest` dice show at least `rest` (all ones) and at most `6 * rest` (all sixes). The face is possible "
    "only if `left - face` lies between those two numbers.",
    "Too small: `left - face > 6 * rest`. Even sixes on all the other dice would not be enough. A larger "
    "face may still work, so this one is skipped with `continue`.",
    "Too large: `left - face < rest`. Even ones on all the other dice would be too much. The faces come in "
    "rising order, so every later face is too large as well: `break`.",
]
# <<< HIDE


def dice_rolls(k: int, total: int) -> list[list[int]]:
    result: list[list[int]] = []
    path: list[int] = []  # the faces rolled so far

    def extend(left: int) -> None:
        """`left` is what the dice that are not yet in the path must add up to."""
        if len(path) == k:
            if left == 0:
                result.append(path[:])
            return
        rest = k - len(path) - 1  # the dice still to roll after this one
        for face in range(1, 7):  # the faces in rising order
            # 1. Check, too small: `face` is so small that the other `rest` dice cannot make up what is
            #    missing. Go on to the next face.
            # >>> SOLUTION
            if left - face > 6 * rest:
                continue
            # <<< SOLUTION
            # 1. Check, too large: `face` leaves less than the other `rest` dice show at the least.
            #    Decide: go on to the next face, or leave the loop?
            # >>> SOLUTION
            if left - face < rest:
                break
            # <<< SOLUTION
            path.append(face)  # 2. choose
            extend(left - face)  # 3. explore
            path.pop()  # 4. undo

    extend(total)
    return result


# >>> HIDE
# Notes
# -----
# Complexity: with both checks every call can be completed to a result, so the number of calls is at most the
#   number of results times k + 1. Without them the tree has 6^k leaves whatever `total` is: 2,176,782,336
#   for twelve dice.
# The twist: the check looks ahead. It is not enough that `face` fits into `left`; the dice that come after
#   it must be able to finish the job, and they have a smallest and a largest total of their own.
# `continue` against `break`: a face that is too small says nothing about the larger faces, so the loop goes
#   on. A face that is too large settles all the faces after it, because they come in rising order: the loop
#   can stop. With `continue` in both places the answers are the same and the loop does a little more work.
# The test `left == 0` in the base case is needed for k = 0. For k >= 1 the two checks already make sure that
#   the last die shows exactly what was left.
# The same two-sided check works for any search with a fixed number of choices and a known smallest and
#   largest choice: "can what is left still be reached, and can it still be avoided?"
# How many sequences there are, without listing them, is a question for a table: the module on dynamic
#   programming.
# <<< HIDE
