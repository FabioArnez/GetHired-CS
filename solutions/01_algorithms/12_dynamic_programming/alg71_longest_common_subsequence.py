"""alg71 · Longest Common Subsequence  (medium · 25 min)

Pattern: 2-D DP over two prefixes                                Similar: LeetCode 1143
Why it matters: the template for every "two sequences" DP: diff tools, sequence alignment,
edit distance (alg74), dynamic time warping. Getting the padded (n + 1) x (m + 1) table and
its indices right under time pressure is the skill being tested.

Problem
-------
Given two strings `a` and `b`, return the length of their longest common subsequence: the
longest string that can be obtained from `a` by deleting characters, and also from `b` by
deleting characters (the kept characters stay in order but need not be contiguous).

Examples
--------
    lcs_length("dynamic", "dramatic")  ->  5      "damic"
    lcs_length("banana", "atana")      ->  4      "aana"
    lcs_length("abc", "def")           ->  0
    lcs_length("", "abc")              ->  0

Constraints
-----------
0 <= len(a), len(b) <= 1000, lowercase letters.

Aim for
-------
O(len(a) * len(b)) time. A full table is fine; mention (or write) the O(min(n, m))-space
version with two rows.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Compare the LAST characters of the two prefixes a[:i] and b[:j]. What if they are equal? "
    "What if they differ?",
    "L[i][j] = LCS length of a[:i] and b[:j]. Equal last characters: L[i-1][j-1] + 1. Different: "
    "max(L[i-1][j], L[i][j-1]) (drop the last character of one of them).",
    "Use an (n + 1) x (m + 1) table whose row 0 and column 0 (empty prefixes) are 0, fill it row by "
    "row, and return L[n][m]. Careful: the characters are a[i - 1] and b[j - 1].",
]
# <<< HIDE


def lcs_length(a: str, b: str) -> int:
    # >>> SOLUTION
    n, m = len(a), len(b)
    # L[i][j] = LCS length of the prefixes a[:i] and b[:j]; row 0 / column 0 = empty prefix -> 0.
    L = [[0] * (m + 1) for _ in range(n + 1)]  # NOT [[0] * (m + 1)] * (n + 1): that aliases rows
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:  # the last characters match: use them both
                L[i][j] = L[i - 1][j - 1] + 1
            else:  # at least one of the two last characters is not in the LCS
                L[i][j] = max(L[i - 1][j], L[i][j - 1])
    return L[n][m]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why taking the match is safe: if a[i-1] == b[j-1], some optimal LCS ends with that pair
#   (exchange argument: any LCS that uses a[i-1] or b[j-1] elsewhere can be re-matched to it).
#
# Complexity: O(n * m) time and space for the table.
#
# Two-row version, O(min(n, m)) space (swap so that b is the shorter string):
#     prev = [0] * (m + 1)
#     for i in range(1, n + 1):
#         cur = [0] * (m + 1)
#         for j in range(1, m + 1):
#             cur[j] = prev[j - 1] + 1 if a[i - 1] == b[j - 1] else max(prev[j], cur[j - 1])
#         prev = cur
#     return prev[m]
#   With ONE row you must save the diagonal value prev[j - 1] in a variable before you
#   overwrite it: the dependency on the diagonal is what makes the in-place version fiddly.
#
# Common bugs:
#   * [[0] * (m + 1)] * (n + 1): all rows are the same list object.
#   * Mixing up table indices (i, j) and string indices (i - 1, j - 1).
#   * Adding 1 in the "different" branch, or taking max of all three in the "equal" branch
#     (harmless but shows the recurrence is not understood).
#
# Follow-ups interviewers ask:
#   * Return the subsequence itself?  Keep the full table and walk back from (n, m): on a match
#     step diagonally and emit the character, otherwise move towards the larger neighbour.
#   * Longest common SUBSTRING (contiguous)?  L[i][j] = L[i-1][j-1] + 1 on a match, else 0;
#     the answer is the maximum entry, not L[n][m].
#   * Minimum insertions + deletions to turn a into b?  n + m - 2 * LCS.
#   * Very long, similar sequences (diff of two files)?  Myers' O((n + m) * D) algorithm, where
#     D is the edit distance; Hirschberg's divide and conquer recovers the alignment in O(n + m)
#     space.
# Related: alg74 (edit distance, the same table with costs), alg70 (LIS).
# <<< HIDE
