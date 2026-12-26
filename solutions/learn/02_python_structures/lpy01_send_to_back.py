"""lpy01 · Send One Value to the Back  (easy · 8 min)

Lesson: Lists: a row of numbered slots (learn/02_python_structures)
Kind: complete the missing lines. The loop is given.

Problem
-------
Return a new list with the same values as `items`, except that every value equal to `value` now sits at the
end. The other values keep their original order. `items` itself must not be changed.

Examples
--------
    send_to_back([0, 4, 0, 7, 2], 0)   ->  [4, 7, 2, 0, 0]
    send_to_back([5, 1, 5], 5)         ->  [1, 5, 5]
    send_to_back([3, 1, 2], 9)         ->  [3, 1, 2]     (9 does not occur, so nothing moves)
    send_to_back([], 0)                ->  []

Aim for
-------
O(n) time: one pass that only ever adds at the end of a list. No `remove`, no `insert`, no `pop(0)`.

Similar: LeetCode 283
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Step 4 has two cases. A value equal to `value` is only counted. Every other value goes into `kept`.",
    "Adding at the end is `kept.append(x)`. It moves nothing, so it is O(1).",
    "Step 5: `[value] * moved` is a list that holds `value` `moved` times. Put it after `kept` with `+`.",
    "The whole answer: `if x == value: moved += 1` / `else: kept.append(x)`, then `return kept + [value] * moved`.",
]
# <<< HIDE


def send_to_back(items: list[int], value: int) -> list[int]:
    kept: list[int] = []  # 1. the values that stay in front, in their original order
    moved = 0  # 2. how many times `value` was passed over
    for x in items:  # 3. one pass; the input is only read
        # 4. if x equals `value`, count it. Otherwise add x at the end of `kept`.
        # >>> SOLUTION
        if x == value:
            moved += 1
        else:
            kept.append(x)
        # <<< SOLUTION
    # 5. return one new list: the kept values, followed by `value` repeated `moved` times.
    # >>> SOLUTION
    return kept + [value] * moved
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) extra space for the new list.
# The twist: the tempting solution works on the list itself, `items.remove(value)` then `items.append(value)`
#   for every occurrence. Each `remove` searches from the left and then moves everything after the gap one slot
#   to the left, so n/2 occurrences cost about n^2/2 moves. It also changes the caller's list. And inside
#   `for x in items:` it is the pitfall from the lesson: the loop skips the value that slides into the freed
#   slot, and it becomes hard to say whether the result is still right.
# `kept + [value] * moved` runs once, after the loop, so its O(n) cost is paid once. The same `+` inside the
#   loop (`kept = kept + [x]`) would copy the list every round: O(n^2).
# You did not need to store the moved values, only to count them: they are all equal.
# Follow-up an interviewer may ask: do it in place with O(1) extra space. That needs two positions walking
#   the same list (a "read" index and a "write" index): the two-pointers idea, which has its own group of
#   exercises in the gym.
# <<< HIDE
