"""lrec03 · Count the Runs, by Halves  (easy · 10 min)

Lesson: Recursion that branches: the tree of calls and its cost (learn/08_recursion)
Kind: complete the missing lines. The base case and the middle are given.

Problem
-------
A run is a stretch of equal values that cannot be made longer: [7, 7, 2, 2, 2, 7] has three runs (7 7, then
2 2 2, then 7). Return the number of runs among `nums[lo]` to `nums[hi]`, both ends included.

Write it as a recursion on halves: count the runs of the left half and of the right half, then join the two
answers. Joining takes one look at the two values next to the cut.

Examples
--------
    count_runs([7, 7, 2, 2, 2, 7], 0, 5)  ->  3
    count_runs([7, 7, 2, 2, 2, 7], 1, 3)  ->  2     (7, then 2 2)
    count_runs([4, 4, 4, 4], 0, 3)        ->  1
    count_runs([1, 2, 3], 0, 2)           ->  3
    count_runs([5], 0, 0)                 ->  1

Constraints
-----------
1 <= len(nums) <= 10^5, 0 <= lo <= hi < len(nums).

Aim for
-------
2n - 1 calls for a range of n values and a call stack about log2(n) deep. Pass positions, not slices.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Part 2: the left half is the range lo to mid, the right half is mid + 1 to hi. Trust both calls to keep the promise.",
    "Part 3: adding the two answers is nearly right. Try [4, 4, 4, 4] on paper: each half has one run, and so has the whole range.",
    "A run that crosses the cut was counted once in each half. It crosses exactly when nums[mid] == nums[mid + 1].",
    "Return left + right - 1 when nums[mid] == nums[mid + 1], and left + right otherwise.",
]
# <<< HIDE


def count_runs(nums: list[int], lo: int, hi: int) -> int:
    if lo == hi:  # 1. base case: one value is one run
        return 1
    mid = (lo + hi) // 2
    # 2. smaller calls: the runs of the left half and the runs of the right half.
    # >>> SOLUTION
    left = count_runs(nums, lo, mid)
    right = count_runs(nums, mid + 1, hi)
    # <<< SOLUTION
    # 3. one step: join the two answers into the answer for lo to hi.
    # >>> SOLUTION
    if nums[mid] == nums[mid + 1]:  # one run crosses the cut: it was counted in both halves
        return left + right - 1
    return left + right
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: n leaves and n - 1 joins, so 2n - 1 calls and O(n) time. The stack is about log2(n) frames
#   deep, so O(log n) extra space: 100,000 values need 18 frames.
# The twist was the join. The two halves are solved without knowing about each other, so anything that
#   crosses the cut has to be repaired in the one step. Here the repair is one comparison. In merge sort it
#   is the whole merge, and in many tree problems it is the path that goes through the root.
# The ranges must not overlap and must not leave a gap: lo..mid and mid + 1..hi. With lo..mid and mid..hi the
#   value at mid is counted twice, and a range of two values (lo + 1 == hi) calls itself for ever.
# No call repeats: every (lo, hi) occurs once in the tree, so remembering answers would gain nothing.
# A loop does this in one pass with O(1) memory (count the positions where nums[i] != nums[i - 1], plus one).
#   The exercise is about the shape, which you will need where no simple loop exists.
# <<< HIDE
