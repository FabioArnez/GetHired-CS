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


def cheapest_to_equal(a: str, b: str, cost_a: int, cost_b: int) -> int:
    n, m = len(a), len(b)
    # 1. the cell: dp[i][j] = the lowest price that makes the first i letters of a
    #    and the first j letters of b equal
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    # 3. the base cases: one of the two prefixes is empty
    for i in range(1, n + 1):
        # column 0: the prefix of b is empty
        # TODO: your code here
        raise NotImplementedError
    for j in range(1, m + 1):
        # row 0: the prefix of a is empty
        # TODO: your code here
        raise NotImplementedError
    # 4. the order: row by row, so the cells above and to the left are filled
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]  # 2. equal last letters: keep both, pay nothing
            else:
                # 2. different last letters: delete one of them. Each way has its own
                #    neighbouring cell and its own price. Take the cheaper.
                # TODO: your code here
                raise NotImplementedError
    return dp[n][m]  # 5. the answer: both whole words
