"""alg16 · Longest Repeating Character Replacement  (medium · 25 min)

Pattern: variable-size sliding window with a validity condition on counts    Similar: LeetCode 424
Why it matters: the step up from alg15. The window is no longer "valid if no repeats" but "valid
if a formula on its letter counts holds", which is how most window problems look. The interview
question is whether you can state that formula (window length - most frequent count <= k).

Problem
-------
`s` consists of uppercase English letters. You may change at most `k` characters of `s`, each
into any uppercase letter. Return the length of the longest substring that can be made of a
single repeated letter.

Examples
--------
    character_replacement("ABAB", 2)     ->  4      change both B (or both A): "AAAA"
    character_replacement("AABABBA", 1)  ->  4      change the middle A: "AABBBBA" has "BBBB"
    character_replacement("ABCD", 0)     ->  1      no changes allowed
    character_replacement("", 3)         ->  0

Constraints
-----------
0 <= len(s) <= 10^5, 0 <= k <= len(s), s contains only 'A'..'Z'.

Aim for
-------
O(n) time (O(26 n) is fine), O(26) extra space.
"""

from __future__ import annotations


def character_replacement(s: str, k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
