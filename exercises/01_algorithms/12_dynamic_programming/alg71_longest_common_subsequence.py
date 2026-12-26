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


def lcs_length(a: str, b: str) -> int:
    # TODO: your code here
    raise NotImplementedError
