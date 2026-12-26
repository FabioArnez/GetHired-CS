"""lwin03 · Longest Stretch With At Most k Zeros  (easy · 10 min)

Lesson: A window that grows and shrinks (learn/04_two_pointers_windows)
Kind: complete the missing lines. The loop and the record step are given.

Problem
-------
Return the length of the longest stretch of consecutive values of `nums` that contains at most `k` zeros
(`k >= 0`). The values that are not zero may be anything, and any number of them is allowed.

Examples
--------
    longest_few_zeros([1, 0, 3, 0, 0, 2, 5], 1)   ->  3     (1, 0, 3 or 0, 2, 5)
    longest_few_zeros([1, 0, 3, 0, 0, 2, 5], 2)   ->  5     (3, 0, 0, 2, 5)
    longest_few_zeros([0, 0, 4, 4, 0], 0)         ->  2     (4, 4: no zero is allowed)
    longest_few_zeros([0, 0], 0)                  ->  0     (every stretch of one or more values holds a zero)
    longest_few_zeros([6, 7], 5)                  ->  2     (the whole list)
    longest_few_zeros([], 3)                      ->  0

Aim for
-------
O(n) time and O(1) extra space. Each position enters the window once and leaves it at most once.

Similar: LeetCode 1004
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The window state is one number: how many zeros are inside nums[left..right]. Which values change that "
    "number when they enter, and which do not?",
    "Step 1, grow: `if nums[right] == 0: zeros += 1`. A value that is not zero changes nothing.",
    "Step 2, shrink: `while zeros > k:`. Inside the loop the value at `left` leaves: if it is a zero, "
    "`zeros -= 1`. Then `left += 1`, whether it was a zero or not.",
]
# <<< HIDE


def longest_few_zeros(nums: list[int], k: int) -> int:
    left = 0
    zeros = 0  # the window state: how many zeros are inside nums[left..right]
    best = 0
    for right in range(len(nums)):
        # 1. grow: take nums[right] into the window state
        # >>> SOLUTION
        if nums[right] == 0:
            zeros += 1
        # <<< SOLUTION
        # 2. shrink: while the window holds more than k zeros, take nums[left] out and move left
        # >>> SOLUTION
        while zeros > k:
            if nums[left] == 0:
                zeros -= 1
            left += 1
        # <<< SOLUTION
        # 3. record: the window is valid again, and it is the longest valid one that ends at right
        best = max(best, right - left + 1)
    return best


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, because `left` only moves forward: at most n shrink steps over the whole run, however
#   they are spread over the rounds. O(1) extra space.
# The twist: the state is a count of one kind of item, so only some items change it. A value that is not zero
#   enters and leaves without touching `zeros`, but it still enters and leaves: `left += 1` runs for every
#   value that is taken out. Putting `left += 1` inside the `if` makes the loop run for ever on [5, 0, 0], k = 1.
# With k = 0 the window can become empty: after a zero enters, the loop removes everything up to and including
#   it, `left` is `right + 1` and the length `right - left + 1` is 0. Nothing special is needed for that case.
# Growing can only add a zero and shrinking can only remove one, which is the property a window needs.
# The same code answers "the longest run of 1s if you may flip at most k zeros": the flipped zeros are the
#   zeros the window is allowed to hold.
# <<< HIDE
