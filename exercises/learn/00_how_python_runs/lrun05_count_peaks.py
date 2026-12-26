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


def count_peaks(nums: list[int]) -> int:
    peaks = 0
    # 1. first round: set `first` to the smallest i for which nums[i - 1] is the left neighbour of position i.
    # 2. last round: set `last` to the largest i for which nums[i + 1] exists.
    # TODO: your code here
    raise NotImplementedError
    for i in range(first, last + 1):  # 3. stop is last + 1, because range stops before its end
        if nums[i] > nums[i - 1] and nums[i] > nums[i + 1]:
            peaks += 1
    # 4. hand the count back to the caller.
    # TODO: your code here
    raise NotImplementedError
