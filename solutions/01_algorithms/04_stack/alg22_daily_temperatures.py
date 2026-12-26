"""alg22 · Daily Temperatures  (medium · 25 min)

Pattern: monotonic stack ("next greater element")                   Similar: LeetCode 739
Why it matters: "for each item, find the next item that is larger" appears everywhere - stock
spans, histogram areas, time-to-threshold in a signal. The monotonic stack turns the O(n^2) scan
into O(n), and explaining WHY it is O(n) (each index is pushed and popped once) is the real test.

Problem
-------
`temps[i]` is the temperature on day i. Return a list `wait` of the same length where `wait[i]` is
the number of days after day i until a strictly warmer day. If no later day is warmer, `wait[i]`
is 0.

Examples
--------
    daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73])  ->  [1, 1, 4, 2, 1, 1, 0, 0]
    daily_temperatures([30, 40, 50, 60])                  ->  [1, 1, 1, 0]
    daily_temperatures([50, 50, 50])                      ->  [0, 0, 0]     equal is not warmer
    daily_temperatures([])                                ->  []

Constraints
-----------
0 <= len(temps) <= 10^5, 30 <= temps[i] <= 100.

Aim for
-------
O(n) time, O(n) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Brute force: for each day scan forward until something warmer: O(n^2) when temperatures keep falling. "
    "Which days are still 'waiting' for an answer at any moment?",
    "The days still waiting always have non-increasing temperatures (otherwise the later, warmer one would "
    "already have answered the earlier one). Keep their indices on a stack.",
    "For each day i: while the stack is non-empty and temps[i] > temps[stack top], pop j and set "
    "wait[j] = i - j. Then push i. Days left on the stack at the end keep wait = 0.",
]
# <<< HIDE


def daily_temperatures(temps: list[int]) -> list[int]:
    # >>> SOLUTION
    wait = [0] * len(temps)
    stack: list[int] = []  # indices of days still waiting; their temps are non-increasing bottom->top
    for i, t in enumerate(temps):
        # Day i answers every waiting day that is strictly colder.
        while stack and t > temps[stack[-1]]:
            j = stack.pop()
            wait[j] = i - j
        stack.append(i)
    return wait  # indices left on the stack never found a warmer day: they keep 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (each index pushed once, popped at most once - the while loop's total work
#   over the whole run is n, even though one iteration can pop many), O(n) space.
# Template, "next greater element to the right":
#     stack = []                     # indices, values monotone
#     for i, x in enumerate(a):
#         while stack and x > a[stack[-1]]:    # x is the answer for the popped index
#             ans[stack.pop()] = i
#         stack.append(i)
#   Flip > to < for "next smaller"; iterate from the right to get "previous greater"; use >= to
#   treat equal values as "greater".
# Common bugs:
#   * Pushing values instead of indices (you need the index to compute the distance).
#   * Using >= in the comparison: equal temperatures would count as warmer.
# Follow-ups interviewers ask:
#   * Circular array (LeetCode 503)?  Iterate i over range(2n) using a[i % n], only push i < n.
#   * Largest rectangle in a histogram (LeetCode 84)?  For each bar, previous and next smaller bars
#     via the same stack: area = h * (next_smaller - prev_smaller - 1).
#   * Online "stock span" (LeetCode 901)?  Stack of (price, span) pairs, merging spans on pop.
#   * Temperatures bounded to 30..100?  A right-to-left scan with an array next[t] of the nearest day
#     with temperature t also works in O(71 n); nice to mention, not needed.
# Related: alg18 (monotonic deque = monotonic stack + expiry at the front).
# <<< HIDE
