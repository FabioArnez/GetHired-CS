"""lhash01 · First Value Whose Opposite Came Earlier  (easy · 8 min)

Lesson: Have I seen this before? (learn/03_hashing)
Kind: complete the missing lines. The loop is given.

Problem
-------
Walk through `nums` from left to right and return the first value `x` whose opposite `-x` appeared at an
earlier position. Return `None` if there is no such value.

Zero is its own opposite, so a second zero counts.

Examples
--------
    first_opposite([3, 5, -3, -5])   ->  -3     (3 came earlier)
    first_opposite([1, 2, 3])        ->  None
    first_opposite([0, 4, 0])        ->  0      (the second zero)
    first_opposite([0, 4])           ->  None   (one zero is not a pair)

Aim for
-------
O(n) time, O(n) extra space, one pass.
"""

from __future__ import annotations


def first_opposite(nums: list[int]) -> int | None:
    seen: set[int] = set()  # 1. create the memory
    for x in nums:  # 2. walk the input once
        # 3. ask the memory first: was the opposite of x seen earlier? If so, return x.
        # TODO: your code here
        raise NotImplementedError
        # 4. then remember the current value.
        # TODO: your code here
        raise NotImplementedError
    return None
