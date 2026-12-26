"""ldp10 · Sell From Either End  (medium · 15 min)

Lesson: Harder tables: three choices, ranges, and reading the answer back (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
A shelf holds cheeses in a row, and `prices[i]` is the base price of the cheese at position `i`. Every week you
sell exactly one cheese, and you can reach only the two ends of the row: you take the cheese that is at the left
end or the one that is at the right end of what is still on the shelf. The cheeses ripen, so a cheese sold in
week `w` brings `w` times its base price. The first sale is in week 1, the next one in week 2, and so on until
the shelf is empty.

Return the largest total that can be earned. An empty shelf earns 0.

Examples
--------
    best_sale([3, 1, 2])     ->  13     sell the 2, then the 1, then the 3:  1*2 + 2*1 + 3*3
    best_sale([4, 1, 5, 3])  ->  35     sell 4, 1, 3, 5:  1*4 + 2*1 + 3*3 + 4*5
                                        (always selling the cheaper end first gives only 34)
    best_sale([5, 5])        ->  15     1*5 + 2*5
    best_sale([7])           ->  7
    best_sale([])            ->  0

Constraints
-----------
0 <= len(prices) <= 400, 1 <= prices[i] <= 1000.

Aim for
-------
O(n^2) time and space: one cell for every stretch of the shelf. Trying every order of sales is O(2^n).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "What is still on the shelf is always one stretch `prices[i]` to `prices[j]`: only ends are taken. So ask "
    "the question for every stretch: `dp[i][j]` = the most that the cheeses i to j can still earn.",
    "The week is not a third index. If the stretch i to j is what is left, then n - (j - i + 1) cheeses are "
    "sold already, so the next sale is in week n - (j - i).",
    "Two choices, each landing in a shorter stretch: sell the left end, `week * prices[i] + dp[i + 1][j]`, or "
    "the right end, `week * prices[j] + dp[i][j - 1]`. Take the larger.",
    "Base case: a stretch of one cheese is sold last, in week n: `dp[i][i] = n * prices[i]`. Fill by length, "
    "2 to n, and return `dp[0][n - 1]`.",
]
# <<< HIDE


def best_sale(prices: list[int]) -> int:
    # >>> SOLUTION
    n = len(prices)
    if n == 0:
        return 0
    # dp[i][j] = the most that the cheeses i..j can still earn when they are what is left on the shelf
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = n * prices[i]  # the last cheese is sold in week n
    for length in range(2, n + 1):  # shorter stretches first: a cell needs the stretches one cheese shorter
        week = n - length + 1  # n - length cheeses are gone, so this is the week of the next sale
        for i in range(n - length + 1):
            j = i + length - 1
            sell_left = week * prices[i] + dp[i + 1][j]
            sell_right = week * prices[j] + dp[i][j - 1]
            dp[i][j] = max(sell_left, sell_right)
    return dp[0][n - 1]  # the whole shelf
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time and space: about n^2 / 2 stretches, O(1) work for each.
# The five questions: the cell is a stretch i..j; it needs the two stretches that are one cheese shorter
#   (i+1..j and i..j-1); the base cases are the stretches of one cheese, on the diagonal; the order is by
#   length; the answer is the whole shelf, dp[0][n - 1], in the top-right corner.
# The twist: the week looks like a third thing to keep track of, but the stretch already tells it. A stretch of
#   `length` cheeses means n - length are sold, so the next sale is week n - length + 1.
# Why not greedy? "Sell the cheaper end first" looks right and fails on [4, 1, 5, 3]: it sells 3, 4, 1, 5 for
#   34, while 4, 1, 3, 5 earns 35. Selling the 4 first uncovers the 1, so the cheapest cheese goes in week 2
#   and not in week 3. An end hides what is behind it, so the choice needs the whole stretch.
# Follow-up: which cheeses, in which order? Walk back from dp[0][n - 1]: at each stretch, see which of the two
#   choices gives the cell's value, record that end, and move to the shorter stretch.
# Related: when two players take turns at the two ends of a row, the table has the same shape; only the meaning
#   of a cell changes.
# <<< HIDE
