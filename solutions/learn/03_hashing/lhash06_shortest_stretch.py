"""lhash06 · Shortest Stretch That Adds Up to a Target  (medium · 20 min)

Lesson: Running totals and a memory (learn/03_hashing)
Kind: write it yourself.

Problem
-------
A stretch of a list is a run of neighbouring values: a slice `nums[i:j]` with `i < j`, so it holds at least
one value. Return the length of the shortest stretch whose values add up to exactly `target`, or `None` if
no stretch does.

The values and the target may be negative or zero.

Examples
--------
    shortest_stretch([1, 1, 1, 2, 1], 3)   ->  2      ([1, 2]; the stretch [1, 1, 1] is longer)
    shortest_stretch([3, 1, 2], 3)         ->  1      ([3] alone; [1, 2] also works but is longer)
    shortest_stretch([5, -2, 4], 7)        ->  3      (the whole list)
    shortest_stretch([4, 0, 6], 0)         ->  1      (the single 0)
    shortest_stretch([2, -2, 3], 0)        ->  2      ([2, -2])
    shortest_stretch([1, 2], 0)            ->  None   (the empty stretch does not count)
    shortest_stretch([1, 2, 3], 7)         ->  None

Constraints
-----------
0 <= len(nums) <= 10^5. Values and target are integers.

Aim for
-------
O(n) time, O(n) extra space, one pass.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Keep a running total. A stretch that ends at the current position adds up to `target` exactly when "
    "some earlier running total equals `total - target`.",
    "The answer is a length, so the memory must say where each running total occurred: a dict from total "
    "to the number of values read at that moment, starting as `{0: 0}`.",
    "A total can occur at several places. For the shortest stretch you want the nearest one, so store the "
    "latest place: overwrite the entry on every round.",
    "Each round: `total += x`; if `total - target in where`, compare `j - where[total - target]` with the "
    "best so far; then `where[total] = j`. Ask before you store, or a target of 0 matches the empty stretch.",
]
# <<< HIDE


def shortest_stretch(nums: list[int], target: int) -> int | None:
    # >>> SOLUTION
    where: dict[int, int] = {0: 0}  # running total -> the latest count of values read that gave it
    total = 0
    best: int | None = None
    for j, x in enumerate(nums, start=1):  # j = how many values have been read
        total += x
        start = where.get(total - target)  # ask first: the nearest earlier place with the total we need
        if start is not None and (best is None or j - start < best):
            best = j - start
        where[total] = j  # then remember, overwriting: a later place gives a shorter stretch
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space (up to n + 1 different running totals).
# What completes an answer: an earlier running total equal to `total - target`, because the sum of
#   nums[i:j] is (total after j values) - (total after i values).
# What must be remembered: for each running total, the LATEST place it occurred. The stretch runs from
#   that place to the current one, so a later start means a shorter stretch. For the longest stretch
#   it is the other way round: keep the first place and never overwrite it.
# The memory starts as {0: 0}: before any value is read the total is 0. Without it, [3, 1, 2] with
#   target 3 misses the stretch [3], which starts at the very beginning.
# Ask before storing: with target 0 the code looks up `total` itself. Stored first, the current
#   place would be found, giving a stretch of length 0.
# Why not move two pointers along the list, growing a window and shrinking it when its sum passes
#   the target? That needs "a longer stretch has a larger sum", which is false as soon as a value is
#   negative. On [8, -1] with target 7 the window drops the 8 when the sum passes 7 and never sees
#   that the -1 would have brought it back.
# The brute force tries every start and extends to the right with a running sum: O(n^2).
# <<< HIDE
