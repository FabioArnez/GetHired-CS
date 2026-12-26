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
            # TODO: your code here
            raise NotImplementedError
            # 1. Check, too large: `face` leaves less than the other `rest` dice show at the least.
            #    Decide: go on to the next face, or leave the loop?
            # TODO: your code here
            raise NotImplementedError
            path.append(face)  # 2. choose
            extend(left - face)  # 3. explore
            path.pop()  # 4. undo

    extend(total)
    return result
