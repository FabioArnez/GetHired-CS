"""lstk04 · The Span of a Price  (medium · 18 min)

Lesson: A stack kept in order: the next greater value (learn/05_stacks_queues)
Kind: write it yourself.

Problem
-------
`prices[i]` is the price of a share on day `i`. The span of a day is the number of days in a row, ending on
that day and counting it, on which the price was not higher than on that day. To find it by hand, start on
the day itself and go back one day at a time for as long as the price is the same or lower.

Return the list of the spans of all the days.

Examples
--------
    price_spans([7, 3, 4, 4, 2, 5, 9])  ->  [1, 1, 2, 3, 1, 5, 7]
        day 2 (price 4): days 1 and 2, then day 0 (price 7) is higher                 ->  2
        day 3 (price 4): days 1, 2 and 3; the equal price of day 2 does not stop it   ->  3
        day 5 (price 5): days 1 to 5                                                  ->  5
        day 6 (price 9): no earlier price is higher, so every day counts              ->  7
    price_spans([5, 4, 3])              ->  [1, 1, 1]
    price_spans([2, 2, 2])              ->  [1, 2, 3]
    price_spans([])                     ->  []

Constraints
-----------
0 <= len(prices) <= 10^5, and 1 <= prices[i] <= 10^9.

Aim for
-------
O(n) time and O(n) extra space. Going back day by day is O(n^2) when the prices only rise.

Similar: LeetCode 901
"""

from __future__ import annotations


def price_spans(prices: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
