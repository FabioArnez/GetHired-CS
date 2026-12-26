"""alg15 · Longest Substring Without Repeating Characters  (medium · 20 min)

Pattern: variable-size sliding window + last-seen index map          Similar: LeetCode 3
Why it matters: the canonical variable-size window. Once you can say the window invariant out
loud ("s[left:right+1] never contains a repeated character") the rest of this folder is
variations. It is one of the most frequently used warm-ups in general coding loops.

Problem
-------
Given a string `s`, return the length of the longest substring (contiguous run of characters)
in which no character appears twice.

Examples
--------
    length_of_longest_substring("abcabcbb")  ->  3      "abc"
    length_of_longest_substring("bbbbb")     ->  1      "b"
    length_of_longest_substring("pwwkew")    ->  3      "wke" ("pwke" is not contiguous)
    length_of_longest_substring("")          ->  0

Constraints
-----------
0 <= len(s) <= 10^5. Any characters (letters, digits, spaces, symbols, non-ASCII).

Aim for
-------
O(n) time: each character enters the window once and leaves it at most once.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Checking every substring is O(n^2) or worse. Instead keep a window s[left:right+1] with no repeats "
    "and grow it one character at a time.",
    "When s[right] is already inside the window, the window must shrink from the left until that "
    "earlier copy is gone. The window never needs to move left again.",
    "Store the last index where you saw each character. If last[ch] >= left, jump left to last[ch] + 1. "
    "Then record last[ch] = right and update best with right - left + 1.",
]
# <<< HIDE


def length_of_longest_substring(s: str) -> int:
    # >>> SOLUTION
    last: dict[str, int] = {}  # character -> the last index where we saw it
    left = 0  # invariant: s[left:right+1] has no repeated character
    best = 0
    for right, ch in enumerate(s):
        # Only a copy INSIDE the window matters. Without the `>= left` check, "abba" would
        # move left backwards when we reach the final "a".
        if last.get(ch, -1) >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(min(n, alphabet)) space for the dictionary.
# Two equivalent styles:
#   * "Jump" (above): remember last indices and move `left` directly past the repeat.
#   * "While-shrink": keep a set of the window's characters; when s[right] is in it,
#     remove s[left] and advance left until it is not. Still O(n): each index is added once
#     and removed at most once (amortised argument - say it out loud).
# Common bugs:
#   * Forgetting `last[ch] >= left` (test "abba": the answer is 2, the bug gives 3).
#   * Updating best before fixing the window, or using right - left instead of right - left + 1.
#   * Returning the substring when the length was asked (or vice versa): read the signature.
# Follow-ups interviewers ask:
#   * Return the substring itself?  Also store best_left when best improves.
#   * At most k distinct characters (LeetCode 340)?  Counter of the window; while len(counter) > k
#     shrink from the left, deleting keys whose count reaches 0.
#   * Streaming input?  The jump version works online with O(alphabet) memory.
# Related: alg16 (window valid while a condition on counts holds), alg17 (minimum window).
# <<< HIDE
