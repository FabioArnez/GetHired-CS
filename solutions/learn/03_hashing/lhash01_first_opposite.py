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

# >>> HIDE
HINTS = [
    "Part 3: standing at x, which value completes an answer? Ask whether that value is in `seen`.",
    "The question is `if -x in seen:`, and then you can return x straight away.",
    "Part 4 is `seen.add(x)`. It must come after the question, or a single 0 would find itself.",
]
# <<< HIDE


def first_opposite(nums: list[int]) -> int | None:
    seen: set[int] = set()  # 1. create the memory
    for x in nums:  # 2. walk the input once
        # 3. ask the memory first: was the opposite of x seen earlier? If so, return x.
        # >>> SOLUTION
        if -x in seen:
            return x
        # <<< SOLUTION
        # 4. then remember the current value.
        # >>> SOLUTION
        seen.add(x)
        # <<< SOLUTION
    return None


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space.
# The only change from first_repeat is the question: `-x in seen` instead of `x in seen`.
#   That is the skill: keep the four parts, and work out what completes an answer.
# Asking before adding makes [0, 4] return None: the single zero is not in the set yet when it is asked about.
# <<< HIDE
