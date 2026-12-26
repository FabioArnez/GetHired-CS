"""lwin04 · Shortest Stretch With k Different Values  (medium · 18 min)

Lesson: A window that grows and shrinks (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
Return the length of the shortest stretch of consecutive values of `nums` that contains at least `k`
different values (`k >= 1`). Return 0 if no stretch does, which happens when the whole list holds fewer than
`k` different values.

Examples
--------
    shortest_k_different([1, 1, 2, 1, 3, 3], 3)   ->  3     (2, 1, 3)
    shortest_k_different([1, 1, 2, 1, 3, 3], 2)   ->  2     (1, 2)
    shortest_k_different([1, 2, 2, 2, 3], 3)      ->  5     (the only 1 and the only 3 sit at the two ends)
    shortest_k_different([5, 5, 5], 1)            ->  1
    shortest_k_different([5, 5, 5], 2)            ->  0     (only one value occurs)
    shortest_k_different([], 1)                   ->  0

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= k <= 10^5. Values are integers.

Aim for
-------
O(n) time: each position enters the window once and leaves it at most once. O(n) extra space at most, for
the counts of the values in the window.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The question asks for the shortest valid stretch. Say first when a window is valid here, and which "
    "window state lets you check that in one step.",
    "State: a dict `counts` (value -> copies inside the window). The window is valid when `len(counts) >= k`.",
    "Use the 'shortest' template: grow, then `while len(counts) >= k:` record `right - left + 1` FIRST, and "
    "only then take `nums[left]` out and move `left`.",
    "Taking a value out: lower its count, and delete the key when the count reaches 0. Start `best` at "
    "`len(nums) + 1`, and return 0 if it still has that value at the end.",
]
# <<< HIDE


def shortest_k_different(nums: list[int], k: int) -> int:
    # >>> SOLUTION
    counts: dict[int, int] = {}  # the window state: value -> copies inside nums[left..right]
    left = 0
    best = len(nums) + 1  # longer than any stretch, so it means "nothing found yet"
    for right in range(len(nums)):
        x = nums[right]
        counts[x] = counts.get(x, 0) + 1  # 1. grow
        while len(counts) >= k:  # 2. while the window is valid:
            best = min(best, right - left + 1)  # record it,
            out = nums[left]  # then shrink
            counts[out] -= 1
            if counts[out] == 0:
                del counts[out]  # or len(counts) would count a value that has left
            left += 1
    if best > len(nums):
        return 0  # no window was ever valid
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. `left` only moves forward, so the inner loop runs at most n times over the whole
#   run. Space: the dict holds at most one key per different value in the window.
# The twist: the lesson showed the dict of counts with the "longest" template and the "shortest" template with
#   a sum. Here the two meet. The order inside the loop is what matters: record while the window is still
#   valid, then shrink. Recording after the loop would measure a window that has lost a value it needed.
# Why a window works: growing can only add a different value, shrinking can only remove one. So once a window
#   is valid it stays valid as it grows, and the only question for each `right` is how far `left` can follow.
# Why the loop stops: k >= 1, and an empty window holds 0 different values, so `left` never passes `right + 1`.
# Bugs to expect:
#   * Not deleting a count of 0: the window then looks valid for ever and `left` runs off the end of the list.
#   * `while len(counts) > k`: that tests for MORE than k different values.
#   * Returning `len(nums) + 1` when nothing was found.
# Follow-up an interviewer may ask: return the stretch itself. Remember `left` and `right` when `best` improves.
# <<< HIDE
