"""alg03 · Valid Anagram  (easy · 10 min)

Pattern: frequency counting (fixed alphabet array or Counter)       Similar: LeetCode 242
Why it matters: "compare two multisets" is a building block of many string problems (group
anagrams, sliding-window anagram search). It also invites the "what if the alphabet is not
fixed?" follow-up that separates O(1) from O(k) space.

Problem
-------
Given two strings s and t of lowercase English letters, return True if t is a rearrangement
of s: every letter occurs the same number of times in both. Otherwise return False.

Examples
--------
    is_anagram("listen", "silent")  ->  True
    is_anagram("aab", "abb")        ->  False     (same letters, different counts)
    is_anagram("abc", "abcd")       ->  False
    is_anagram("", "")              ->  True

Constraints
-----------
0 <= len(s), len(t) <= 10^5; only 'a'..'z'.

Aim for
-------
O(n) time and O(1) extra space (26 counters). Say why sorting is O(n log n).
"""

from __future__ import annotations


def is_anagram(s: str, t: str) -> bool:
    # TODO: your code here
    raise NotImplementedError
