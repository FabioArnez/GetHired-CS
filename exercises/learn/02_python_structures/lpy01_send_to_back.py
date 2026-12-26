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


def send_to_back(items: list[int], value: int) -> list[int]:
    kept: list[int] = []  # 1. the values that stay in front, in their original order
    moved = 0  # 2. how many times `value` was passed over
    for x in items:  # 3. one pass; the input is only read
        # 4. if x equals `value`, count it. Otherwise add x at the end of `kept`.
        # TODO: your code here
        raise NotImplementedError
    # 5. return one new list: the kept values, followed by `value` repeated `moved` times.
    # TODO: your code here
    raise NotImplementedError
