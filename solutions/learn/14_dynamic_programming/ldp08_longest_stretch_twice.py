"""ldp08 · The Longest Stretch That Occurs Twice  (medium · 15 min)

Lesson: Tables with rows and columns: grids and two strings (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
Return the length of the longest stretch of neighbouring characters that occurs at two different places in the
string `s`. The two occurrences start at different positions, and they may overlap. Return 0 if no character
occurs twice.

Examples
--------
    longest_repeat("banana")    ->  3     "ana" starts at position 1 and at position 3 (the two overlap)
    longest_repeat("abcabcx")   ->  3     "abc" starts at position 0 and at position 3
    longest_repeat("aaaa")      ->  3     "aaa" starts at position 0 and at position 1
    longest_repeat("abcd")      ->  0
    longest_repeat("")          ->  0

Constraints
-----------
0 <= len(s) <= 600.

Aim for
-------
O(n^2) time, with a table of (n + 1) by (n + 1) cells or two rows of it.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The lesson compared the letters of two words in a table. Here both words are `s`: a cell is about two "
    "positions of the same string.",
    "Let `dp[i][j]` be the length of the longest stretch that ends with the i-th letter and, a second time, "
    "with the j-th letter. If `s[i - 1] == s[j - 1]`, it is `dp[i - 1][j - 1] + 1`, otherwise 0.",
    "Every position matches itself, so the cells with `i == j` must be left out: let `j` run from `i + 1` to "
    "`n` only. The two occurrences then end at different positions.",
    "The answer is the largest cell, wherever it is: keep `best = max(best, dp[i][j])` while you fill.",
]
# <<< HIDE


def longest_repeat(s: str) -> int:
    # >>> SOLUTION
    n = len(s)
    # dp[i][j], for i < j: the length of the longest stretch that ends with the i-th letter of s and, a second
    # time, with the j-th letter. Row 0 and column 0 stand for "no letters yet" and stay 0.
    dp = [[0] * (n + 1) for _ in range(n + 1)]
    best = 0
    for i in range(1, n + 1):
        for j in range(i + 1, n + 1):  # j > i: a position is never compared with itself
            if s[i - 1] == s[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                best = max(best, dp[i][j])
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time and space. A row reads only the row above, so two rows bring the space to O(n).
# The twist against the lesson: one string plays both parts. A cell is about two positions of `s`, and the
#   diagonal i == j has to be left out, because every stretch "occurs" where it stands. Only the half of the
#   table with i < j is filled; the other half would be its mirror image.
# As in the lesson, a cell means "ending exactly here", so the answer is the largest cell and not the last one.
# dp[i - 1][j - 1] is never on the diagonal when i < j, so the cell that is read is a legitimate one, or a 0 in
#   row 0.
# If the two occurrences must not overlap: a stretch that ends at i and at j may be at most j - i long, so
#   extend only while `dp[i - 1][j - 1] < j - i` (LeetCode 1062 is the version with overlap).
# Faster ways exist for long strings (binary search on the length with hashing of stretches, suffix arrays);
#   say so if asked, and write the table.
# <<< HIDE
