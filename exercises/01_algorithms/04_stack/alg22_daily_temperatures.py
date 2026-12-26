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


def daily_temperatures(temps: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
