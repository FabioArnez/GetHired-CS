"""alg12 · Container With Most Water  (medium · 20 min)

Pattern: opposite-end two pointers; always move the shorter side        Similar: LeetCode 11
Why it matters: the code is five lines; the interview is about the proof. "Why is it safe to
discard the shorter line?" is an exchange argument, the same style of reasoning used for
greedy algorithms. Being able to state it crisply is a strong signal.

Problem
-------
heights[i] is the height of a vertical line at x = i. Choosing two lines i < j forms a
container holding (j - i) * min(heights[i], heights[j]) units of water. Return the maximum
over all pairs i < j.

Examples
--------
    max_area([2, 5, 1, 3, 4])   ->  12     (lines 1 and 4: width 3, height min(5, 4) = 4)
    max_area([4, 4])            ->  4
    max_area([1, 2, 3, 4, 5])   ->  6      (lines 1 and 4, or 2 and 4)
    max_area([0, 0, 0])         ->  0

Constraints
-----------
2 <= len(heights) <= 10^5, 0 <= heights[i] <= 10^4.

Aim for
-------
O(n) time, O(1) space. Explain why moving the taller pointer can never help.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Brute force is every pair: O(n^2). Start instead with the widest container: lo = 0, hi = n - 1.",
    "Any container that keeps the SHORTER of the two lines and is narrower has a smaller or equal height "
    "and a smaller width. So the shorter line has already given its best.",
    "Record the area, then move the pointer at the shorter line inward (either one if equal). Stop when they meet.",
]
# <<< HIDE


def max_area(heights: list[int]) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(heights) - 1
    best = 0
    while lo < hi:
        h = min(heights[lo], heights[hi])
        best = max(best, (hi - lo) * h)
        # The shorter line limits the height. Paired with any line between lo and hi it gets a
        # narrower container that is at most as tall, so it cannot beat the area just recorded.
        if heights[lo] < heights[hi]:
            lo += 1
        else:
            hi -= 1
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space: each step discards one line.
# Proof sketch to say out loud: suppose heights[lo] <= heights[hi]. For any k with
#   lo < k < hi, area(lo, k) = (k - lo) * min(h[lo], h[k]) <= (hi - lo) * h[lo] = area(lo, hi),
#   because the width shrinks and the height is capped by h[lo]. So every pair that uses lo
#   is dominated by the one we just measured; lo can be discarded. Moving the TALLER side
#   instead can discard the optimum: on [2, 9, 9, 3] it returns 6 instead of 9.
# Ties (equal heights): moving either pointer is safe by the same argument.
# Common confusion: this is NOT trapping rain water (alg13). Here only two lines matter and
#   the lines in between do not block anything.
# Micro-optimisation (optional): after moving, skip lines not taller than the one you just
#   left; they can only give smaller areas.
# Follow-ups: return the pair of indices. A related but different problem: largest rectangle
#   in a histogram, where the bars in between DO limit the height (monotonic stack, 04_stack).
# Related: alg10 (same pointer movement argument), alg13 (trapping rain water).
# <<< HIDE
