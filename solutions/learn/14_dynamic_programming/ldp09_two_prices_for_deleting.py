"""ldp09 · Two Prices for Deleting  (easy · 8 min)

Lesson: Harder tables: three choices, ranges, and reading the answer back (learn/14_dynamic_programming)
Kind: complete the missing lines. The table, the loops and the case of two equal letters are given.

Problem
-------
You may delete letters from the word `a` and from the word `b` until the two words are equal. Deleting one
letter from `a` costs `cost_a`, and deleting one letter from `b` costs `cost_b`. Return the lowest total price.

Two empty words are equal, so deleting everything is always possible. It is rarely the cheapest way.

Examples
--------
    cheapest_to_equal("cart", "chat", 1, 1)   ->  2     (the r of cart and the h of chat)
    cheapest_to_equal("cart", "chat", 5, 2)   ->  7     (the same two letters: 5 + 2)
    cheapest_to_equal("ab", "ba", 3, 1)       ->  4     (one letter from each word, whichever letter is kept)
    cheapest_to_equal("abc", "", 4, 9)        ->  12    (b is empty: all three letters of a must go)
    cheapest_to_equal("", "abc", 4, 9)        ->  27
    cheapest_to_equal("same", "same", 6, 6)   ->  0

Constraints
-----------
0 <= len(a), len(b) <= 500. 1 <= cost_a, cost_b <= 1000.

Aim for
-------
O(len(a) * len(b)) time and space: one table, filled row by row.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Base cases: when the other prefix is empty, every letter of this prefix has to go. What do i letters of `a` "
    "cost? And j letters of `b`?",
    "`dp[i][0] = i * cost_a` and `dp[0][j] = j * cost_b`.",
    "The choice: the cell above, `dp[i - 1][j]`, is the same question with one letter of `a` fewer. Going there "
    "means deleting a letter of `a`, so it costs `cost_a`. The cell to the left stands for a letter of `b`.",
    "`dp[i][j] = min(dp[i - 1][j] + cost_a, dp[i][j - 1] + cost_b)`: each price inside the `min`, next to its "
    "own neighbour.",
]
# <<< HIDE


def cheapest_to_equal(a: str, b: str, cost_a: int, cost_b: int) -> int:
    n, m = len(a), len(b)
    # 1. the cell: dp[i][j] = the lowest price that makes the first i letters of a
    #    and the first j letters of b equal
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    # 3. the base cases: one of the two prefixes is empty
    for i in range(1, n + 1):
        # column 0: the prefix of b is empty
        # >>> SOLUTION
        dp[i][0] = i * cost_a
        # <<< SOLUTION
    for j in range(1, m + 1):
        # row 0: the prefix of a is empty
        # >>> SOLUTION
        dp[0][j] = j * cost_b
        # <<< SOLUTION
    # 4. the order: row by row, so the cells above and to the left are filled
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]  # 2. equal last letters: keep both, pay nothing
            else:
                # 2. different last letters: delete one of them. Each way has its own
                #    neighbouring cell and its own price. Take the cheaper.
                # >>> SOLUTION
                dp[i][j] = min(dp[i - 1][j] + cost_a, dp[i][j - 1] + cost_b)
                # <<< SOLUTION
    return dp[n][m]  # 5. the answer: both whole words


# >>> HIDE
# Notes
# -----
# Complexity: O(n * m) time and space for words of n and m letters.
# The twist: with one price for every deletion, `1 + min(above, left)` works without knowing which neighbour
#   stands for which word. With two prices you have to know: the cell above has one letter of `a` fewer, so
#   going there deletes from `a`. A solution with the prices swapped passes every test in which they are equal.
# The price belongs inside the `min`: `min(above, left) + cost_a` charges the price of `a` for a letter of `b`.
# The base cases are prices too: column 0 is `i * cost_a`, not `i`.
# Keeping two equal last letters is still never worse than deleting one of them, whatever the two prices are.
# If only the number is wanted, two rows are enough (O(m) space). To say WHICH letters go, keep the whole
#   table and walk back from dp[n][m], as in the lesson.
# <<< HIDE
