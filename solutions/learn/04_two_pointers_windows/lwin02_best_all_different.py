"""lwin02 · Largest Sum of k Different Values in a Row  (easy · 15 min)

Lesson: A window of fixed size: update, do not recompute (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
Look at every stretch of `k` consecutive values of `nums` (`k >= 1`). A stretch counts only if its `k` values
are all different. Return the largest sum of a stretch that counts, or `None` if no stretch counts.

When `k` is larger than the list there is no stretch of `k` values at all, so the answer is `None` as well.

Examples
--------
    best_all_different([1, 5, 4, 2, 9, 9, 9], 3)   ->  15     (4 + 2 + 9; a stretch with two 9s does not count)
    best_all_different([1, 2, 1, 2], 2)            ->  3
    best_all_different([4, 4, 4], 2)               ->  None   (every stretch of two holds a repeat)
    best_all_different([-5, -1, -1, -7], 2)        ->  -6     (-5 + -1; values may be negative)
    best_all_different([7], 1)                     ->  7
    best_all_different([8, 3], 3)                  ->  None   (k is larger than the list)

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= k <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n) time and O(k) extra space. Keep two things about the window, its sum and a dict of counts, and update
both when a value enters and when a value leaves.

Similar: LeetCode 2461
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "A stretch of k values has all its values different exactly when it holds k different values. Which "
    "window state tells you how many different values the window holds?",
    "Keep a dict `counts` (value -> copies in the window) next to a number `total`. The window counts when "
    "`len(counts) == k`.",
    "When a value leaves, lower its count and delete the key when the count reaches 0. Otherwise "
    "`len(counts)` goes on counting a value that is no longer in the window.",
    "Return None at once if `k > len(nums)`. Build the first window from `nums[:k]`. Then for `i` in "
    "`range(k, len(nums))`: `nums[i]` enters and `nums[i - k]` leaves; update `counts` and `total` for both, "
    "then record. Start `best` as None, because a sum may be negative.",
]
# <<< HIDE


def best_all_different(nums: list[int], k: int) -> int | None:
    # >>> SOLUTION
    if k > len(nums):
        return None  # no window at all: say so before nums[:k] quietly returns a shorter list

    counts: dict[int, int] = {}  # value -> copies in the window
    total = 0
    for x in nums[:k]:  # 1. build the first window
        counts[x] = counts.get(x, 0) + 1
        total += x
    best = total if len(counts) == k else None  # 3. record, if this window counts

    for i in range(k, len(nums)):  # 2. slide
        entering, leaving = nums[i], nums[i - k]
        counts[entering] = counts.get(entering, 0) + 1  # add the entering item, to both parts of the state
        total += entering
        counts[leaving] -= 1  # take off the leaving item, from both parts
        if counts[leaving] == 0:
            del counts[leaving]  # a count of zero must go, or len(counts) is too large
        total -= leaving
        if len(counts) == k and (best is None or total > best):  # 3. record
            best = total
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time: every value enters once and leaves once, with O(1) dict work each time.
#   O(k) extra space for the dict. Testing every stretch with `len(set(window)) == k` is O(n * k).
# The twist: the window state has two parts that move together (a sum and a dict of counts), and not every
#   window gives an answer. `len(counts) == k` says "k values, k different ones", so no value repeats.
# Bugs to expect:
#   * Not deleting a count that reached 0: then len(counts) can reach k while the window holds a repeat.
#   * `best = 0` at the start: wrong when every sum is negative, and it hides "no stretch counts".
#   * Updating `total` but forgetting `counts` for one of the two items (or the other way round).
# The check for k > len(nums): without it the first "window" is the whole list, which is shorter than k.
#   Here that happens to do no harm, because fewer than k values cannot be k different values, so `best`
#   stays None. In most window problems it returns a wrong number, so make the check a habit.
# Adding before removing is safe even when the entering and the leaving value are equal: the count goes up
#   by one and down by one, and never touches 0 in between.
# A one-loop form does the same work: for every i add nums[i]; if i >= k also remove nums[i - k]; record
#   when i >= k - 1. It saves the separate first loop and costs two more off-by-one conditions.
# <<< HIDE
