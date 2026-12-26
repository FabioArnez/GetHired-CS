"""alg03 · Valid Anagram  (easy · 10 min)

Pattern: frequency counting (fixed alphabet array or {{Counter :: hash map}})       Similar: LeetCode 242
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

# >>> HIDE
HINTS = [
    "Different lengths can never be anagrams: check that first.",
    "Anagrams have identical letter counts. With 26 letters, a list of 26 ints is enough.",
    "One array: +1 for each letter of s, -1 for each letter of t (index {{ord(ch) - ord('a') :: ch - "
    "'a' :: (ch as u8 - b'a') as usize}}); anagrams leave every entry at 0.",
]
# <<< HIDE


def is_anagram(s: str, t: str) -> bool:
    # >>> SOLUTION
    if len(s) != len(t):
        return False
    counts = [0] * 26  # fixed alphabet: O(1) extra space
    for a, b in zip(s, t):
        counts[ord(a) - ord("a")] += 1
        counts[ord(b) - ord("a")] -= 1
    return all(c == 0 for c in counts)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space (26 ints, independent of n).
# Alternatives:
#   * sorted(s) == sorted(t): O(n log n) time, O(n) space; the easiest to get right.
#   * Counter(s) == Counter(t): O(n) time, O(k) space for k distinct characters; works for any
#     alphabet (Unicode) and is what you would write in production.
# Why the length check matters for the array version: without it, zip stops at the shorter
#   string and "abc" vs "abcd" would wrongly return True.
# Follow-ups:
#   * Unicode input: use a dict/Counter (the alphabet is no longer 26). Mention normalization
#     ("é" can be one code point or two; unicodedata.normalize("NFC", s)).
#   * Find all anagrams of p inside s (LeetCode 438): a sliding window of length len(p) with
#     the same 26-count array, updated in O(1) per step (03_sliding_window).
#   * Minimum number of edits to make them anagrams: sum of positive differences of counts.
# Related: alg04 (group anagrams uses the counts as a hash key), py01 (Counter).
# <<< HIDE
