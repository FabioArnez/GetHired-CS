"""alg17 · Minimum Window Substring  (hard · 35 min)

Pattern: variable-size window, shrink while valid, "missing" counter        Similar: LeetCode 76
Why it matters: the hardest classic window problem and a favourite "hard" in coding loops. It
tests whether you can keep a window's validity in O(1) per step (one integer, `missing`)
instead of re-comparing two histograms every time.

Problem
-------
Given strings `s` and `t`, return the shortest substring (contiguous) of `s` that contains every
character of `t`, counting multiplicity: if `t` has two 'a', the window needs at least two 'a'.
Characters are case-sensitive. If no such window exists, return "". If several shortest windows
exist, return any one of them.

Examples
--------
    min_window("ADOBECODEBANC", "ABC")  ->  "BANC"
    min_window("a", "a")                ->  "a"
    min_window("a", "aa")               ->  ""        t needs two 'a', s has only one
    min_window("xAbyaB", "ab")          ->  "bya"     case-sensitive: 'A' and 'B' do not count
    min_window("baab", "aab")           ->  "baa"     "aab" is also accepted (same length)

Constraints
-----------
0 <= len(s) <= 10^5, 1 <= len(t) <= 10^5, any characters.

Aim for
-------
O(len(s) + len(t)) time: each index enters and leaves the window once, and checking validity
is O(1).
"""

from __future__ import annotations

# >>> HIDE
from collections import Counter

HINTS = [
    "Grow the window to the right until it contains all of t. Then it is valid, and you want it as short "
    "as possible: shrink from the left while it stays valid, recording each valid window.",
    "Keep need = {{Counter(t) :: how often each character occurs in t}}. When a character enters the "
    "window, decrement need[ch]; when it leaves, increment it. need[ch] < 0 means the window has "
    "spare copies of ch.",
    "Comparing two {{Counters :: tables of counts}} at every step is slow. Keep one integer "
    "`missing` = how many characters of t (with multiplicity) the window still lacks: it drops when "
    "need[ch] was > 0 before the decrement, and rises when need[ch] becomes > 0 after the increment. "
    "The window is valid iff missing == 0.",
]
# <<< HIDE


def min_window(s: str, t: str) -> str:
    # >>> SOLUTION
    need = Counter(t)  # how many more of each character the window needs (negative = surplus)
    missing = len(t)  # total characters of t still missing from the window
    left = 0
    best_start, best_len = 0, len(s) + 1  # best_len > len(s) means "no window found yet"
    for right, ch in enumerate(s):
        if need[ch] > 0:  # this copy of ch was actually needed
            missing -= 1
        need[ch] -= 1
        # The window s[left:right+1] is valid: record it, then try to shrink it.
        while missing == 0:
            if right - left + 1 < best_len:
                best_start, best_len = left, right - left + 1
            out = s[left]
            need[out] += 1
            if need[out] > 0:  # we just dropped a copy the window needed
                missing += 1
            left += 1
    return "" if best_len > len(s) else s[best_start : best_start + best_len]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(len(s) + len(t)) time; O(alphabet) space for the counter.
# The shape to remember - "shortest valid window":
#     for right in range(n):            # expand
#         add s[right]
#         while window is valid:        # shrink as far as possible
#             record answer; remove s[left]; left += 1
#   versus "longest valid window" (alg15, alg16): expand, then `while invalid: shrink`, then record.
# Common bugs:
#   * Treating t as a set (ignoring that "aa" needs two copies).
#   * Decrementing `missing` for surplus copies (check need[ch] > 0 BEFORE decrementing).
#   * Recording the window after shrinking instead of before (you record an invalid window).
#   * Slicing s inside the loop to store the best string: O(n) per update; store (start, length).
# Follow-ups interviewers ask:
#   * Without the O(1) `missing` trick?  Compare Counters each step: O(alphabet * n), often OK.
#   * t much shorter than s?  "Filtered s": iterate only over positions whose character is in t.
#   * Permutation of t as a substring (LeetCode 567) / all anagram positions (LeetCode 438)?
#     Fixed-size window of length len(t) with the same counter bookkeeping.
# Related: alg15, alg16 (longest window), alg18 (window with a monotonic deque).
# <<< HIDE
