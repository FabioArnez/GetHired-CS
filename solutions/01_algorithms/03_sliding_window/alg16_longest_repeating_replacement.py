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

# >>> HIDE
HINTS = [
    "Fix a substring. How many changes does it need to become a single letter? Keep the most frequent "
    "letter and change everything else.",
    "So a window is valid when (window length) - (count of its most frequent letter) <= k. Valid windows "
    "stay valid when they shrink, which is exactly what a sliding window needs.",
    "Grow right one step at a time and update the letter counts; while the window is invalid, decrement "
    "the count of s[left] and move left. Record the best window length after each step.",
]
# <<< HIDE


def character_replacement(s: str, k: int) -> int:
    # >>> SOLUTION
    count: dict[str, int] = {}  # letter -> occurrences inside s[left:right+1]
    left = 0
    best = 0
    for right, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        # The window needs (length - most frequent count) changes. max() scans <= 26 keys.
        while (right - left + 1) - max(count.values()) > k:
            count[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(26 n) time as written, O(26) space.
# Why a window works: if a window can be fixed with <= k changes, so can every sub-window
#   (monotone validity). That is the property that lets `left` only move forward.
# The famous O(n) trick: keep max_freq = the largest count seen in ANY window so far and never
#   decrease it, and shrink with `if` instead of `while`. Why that is still correct: the answer
#   can only improve when some letter reaches a new, higher count, so a stale (too high)
#   max_freq only makes us keep a window of the current best length, never report a longer
#   invalid one. It is a nice talking point; the version above is easier to get right live.
# Common bugs:
#   * Using "number of distinct letters" instead of "length - max count".
#   * Forgetting to decrement the count of the character leaving the window.
#   * Off-by-one in the window length (right - left + 1).
# Follow-ups interviewers ask:
#   * Binary array, flip at most k zeros (LeetCode 1004)?  Same window: count zeros inside,
#     shrink while zeros > k.
#   * Return the substring or the target letter?  Remember left and the argmax when best improves.
#   * Arbitrary alphabet?  Keep max_freq with the trick above, or a count-of-counts structure.
# Related: alg15 (validity = no repeats), alg17 (shortest instead of longest window).
# <<< HIDE
