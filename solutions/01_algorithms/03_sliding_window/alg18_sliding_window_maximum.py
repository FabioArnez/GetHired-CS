"""alg18 · Sliding Window Maximum  (hard · 30 min)

Pattern: monotonic deque (indices, values decreasing front to back)         Similar: LeetCode 239
Why it matters: the monotonic deque is the one data structure in this folder you cannot improvise
under pressure. It is 1-D max-pooling with stride 1 done in O(n), and the same trick powers
streaming max/min statistics (e.g. a running peak detector on a sensor or a reward signal).

Problem
-------
Given a list `nums` and a window size `k`, slide a window of length k from the left end to the
right end, one position at a time. Return the list of window maxima: element i of the result is
max(nums[i : i + k]), for i = 0 .. len(nums) - k.

Examples
--------
    max_sliding_window([1, 3, -1, -3, 5, 3, 6, 7], 3)  ->  [3, 3, 5, 5, 6, 7]
    max_sliding_window([9, 8, 7, 6], 2)                ->  [9, 8, 7]
    max_sliding_window([4], 1)                         ->  [4]

Constraints
-----------
1 <= k <= len(nums) <= 10^5, values are arbitrary ints (negative and repeated values allowed).

Aim for
-------
O(n) time, O(k) extra space. The O(n k) "max of every slice" answer is the baseline to state first.
"""

from __future__ import annotations

# >>> HIDE
from collections import deque

HINTS = [
    "Baseline: max(nums[i:i+k]) for every i is O(n k). Which elements can never be the maximum of any "
    "future window?",
    "If j < i and nums[j] <= nums[i], then nums[j] is useless from now on: it leaves the window before "
    "nums[i] does and is not larger. Throw it away.",
    "Keep a {{deque :: deque :: VecDeque}} of INDICES whose values are decreasing from front to "
    "back. For each new i: pop from the back while nums[back] <= nums[i]; append i; pop the front if "
    "it fell out of the window (front <= i - k); once i >= k - 1, the answer is nums[front].",
]
# <<< HIDE


def max_sliding_window(nums: list[int], k: int) -> list[int]:
    # >>> SOLUTION
    dq: deque[int] = deque()  # indices; nums[dq[0]] > nums[dq[1]] > ... (strictly decreasing values)
    out: list[int] = []
    for i, x in enumerate(nums):
        # Anything at the back that is <= x can never be a window maximum again.
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        # The front is the largest value; drop it once it slides out of the window [i-k+1, i].
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:  # the first full window ends at index k-1
            out.append(nums[dq[0]])
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time - every index is appended once and popped at most once (amortised);
#   O(k) space for the deque.
# Why indices and not values: you need positions to know when the front leaves the window.
# Why `<=` when popping (not `<`): equal values are redundant too; either choice is correct as
#   long as you store indices, `<=` just keeps the deque shorter.
# Common bugs:
#   * Storing values, then failing to expire the front correctly with duplicates.
#   * Using a list and list.pop(0): that is O(k) per pop, so O(n k) overall. Use collections.deque.
#   * Off-by-one in the expiry test (front <= i - k) or in when to start emitting (i >= k - 1).
# Alternatives worth naming:
#   * Max-heap of (-value, index) with lazy deletion of expired tops: O(n log n).
#   * Block decomposition (prefix max per block of size k + suffix max): O(n), no deque, and
#     vectorises well - the trick used for fast max-filters in image processing.
# Follow-ups interviewers ask:
#   * Minimum instead of maximum?  Flip the comparison (increasing deque).
#   * Both at once / longest subarray with max - min <= limit (LeetCode 1438)?  Two deques and a
#     variable-size window.
#   * Streaming with an unknown end?  The deque is already online: O(1) amortised per element.
# Related: alg22 (monotonic stack: the same "discard dominated elements" idea without expiry).
# <<< HIDE
