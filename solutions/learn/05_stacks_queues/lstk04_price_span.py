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

# >>> HIDE
HINTS = [
    "Where does going back stop? At the nearest earlier day with a higher price. So this is a 'previous "
    "greater' question, and the span is the distance to that day.",
    "A 'previous' question is answered when the item arrives: pop the days that cannot stop it, and the day "
    "left on top of the stack is the one that does. Which days cannot stop day j? Those with a price that is "
    "the same or lower.",
    "Keep positions on the stack. `while stack and prices[stack[-1]] <= x: stack.pop()`. Then the span is "
    "`j - stack[-1]` if the stack is not empty.",
    "If the stack is empty, no earlier day was higher and all the days so far count: `j + 1`. Then push `j`.",
]
# <<< HIDE


def price_spans(prices: list[int]) -> list[int]:
    # >>> SOLUTION
    spans: list[int] = []
    stack: list[int] = []  # positions of the days that can still stop a later day; their prices fall
    for j, x in enumerate(prices):
        while stack and prices[stack[-1]] <= x:  # a day that is not higher cannot stop day j, or any later day
            stack.pop()
        # The day now on top is the nearest earlier day with a higher price. The span starts on the day after it.
        spans.append(j - stack[-1] if stack else j + 1)
        stack.append(j)
    return spans
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. Each day is pushed once and popped at most once, so the `while` loop runs at most n
#   times in total. O(n) space, reached when the prices only fall.
# The twist: the question does not say "previous greater". You have to see that going back stops at the
#   nearest earlier day with a higher price, and that the span is the distance to it. Positions on the stack
#   give that distance; values would not.
# `<=` and not `<`: an equal price does not stop the count, so an equal day cannot be the answer and is
#   popped. Use the rule from the lesson: for a "previous" question, pop exactly the items that cannot
#   answer x.
# Why a popped day is never needed again: day j is later than it and at least as high, so day j stops every
#   later day that the popped day would have stopped.
# Empty stack: nothing earlier is higher, so the span reaches back to day 0, which is j + 1 days.
# Follow-up: the prices arrive one at a time (a class with a method `next(price)`). The same stack works,
#   because each answer only needs the days before it.
# The gym exercise alg22 asks a "next" question with distances. There, an item gets its answer when it is
#   popped, not when it arrives.
# <<< HIDE
