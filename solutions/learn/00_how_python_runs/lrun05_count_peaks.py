"""lrun05 · Count the Peaks  (easy · 8 min)

Lesson: Calls, loops and tracing by hand (learn/00_how_python_runs)
Kind: complete the missing lines. The loop and its body are given.

Problem
-------
A peak is a position whose value is strictly larger than the value just before it and strictly larger than the
value just after it. The first and the last position are never peaks, because each has only one neighbour.

Return the number of peaks in `nums`.

Examples
--------
    count_peaks([1, 5, 2, 6, 3])   ->  2     (the 5 and the 6)
    count_peaks([1, 2, 3])         ->  0     (3 is at the last position)
    count_peaks([5, 1, 2])         ->  0     (5 is at the first position)
    count_peaks([2, 4, 4, 1])      ->  0     (neither 4 is strictly larger than the other)
    count_peaks([7])               ->  0
    count_peaks([])                ->  0

Aim for
-------
One loop that visits exactly the positions with two neighbours. Trace the first round and the last round on
[5, 1, 2] by hand before you run the tests.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The loop body reads nums[i - 1] and nums[i + 1]. In every round, both must be real neighbours of position i.",
    "For i = 0, nums[i - 1] is nums[-1], which is the last item. Python does not complain, so it is up to you: "
    "the first round must be i = 1.",
    "The largest valid index is len(nums) - 1, and the body reads nums[i + 1]. So the last round is "
    "i = len(nums) - 2.",
    "`first = 1`, `last = len(nums) - 2`, and the function ends with `return peaks`. Without that line the "
    "caller gets None.",
]
# <<< HIDE


def count_peaks(nums: list[int]) -> int:
    peaks = 0
    # 1. first round: set `first` to the smallest i for which nums[i - 1] is the left neighbour of position i.
    # 2. last round: set `last` to the largest i for which nums[i + 1] exists.
    # >>> SOLUTION
    first = 1
    last = len(nums) - 2
    # <<< SOLUTION
    for i in range(first, last + 1):  # 3. stop is last + 1, because range stops before its end
        if nums[i] > nums[i - 1] and nums[i] > nums[i + 1]:
            peaks += 1
    # 4. hand the count back to the caller.
    # >>> SOLUTION
    return peaks
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: the lesson's loop looked one position back, so only its first round needed care. This body looks
#   both ways, so both ends of the range have to move in by one.
# The two wrong bounds fail in different ways:
#   `first = 0` raises nothing. In round 0, nums[i - 1] is nums[-1], the last item, so [5, 1, 2] reports a peak
#   at position 0 (5 > 2 and 5 > 1). A silent wrong answer.
#   `last = len(nums) - 1` reads nums[len(nums)] in the final round and raises IndexError.
# Short lists need no special case: for fewer than 3 items, range(1, len(nums) - 1) produces nothing, the body
#   never runs and the function returns 0. Check it by tracing [] and [7].
# Without step 4 the body ends without a `return`, and the call hands back None, whatever `peaks` holds.
# Cost: one pass, one step per position, no extra memory.
# <<< HIDE
