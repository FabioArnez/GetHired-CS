"""alg09 · Valid Palindrome with One Deletion  (easy · 15 min)

Pattern: two pointers from both ends; branch once at the first mismatch      Similar: LeetCode 680
Why it matters: the gentlest two-pointer problem with a real trap. At the first mismatch you
do not know which side to delete, and a greedy choice fails; the fix (try both, each in O(n))
shows you can reason about correctness, not just pattern-match.

Problem
-------
Given a string s, return True if s is a palindrome or can be made one by deleting exactly one
character. Characters are compared exactly (case-sensitive, nothing is filtered out).

Examples
--------
    almost_palindrome("racecar")   ->  True     (already a palindrome)
    almost_palindrome("radkar")    ->  True     (delete 'k')
    almost_palindrome("cbbcc")     ->  True     (delete the 'c' at index 3)
    almost_palindrome("abcda")     ->  False

Constraints
-----------
0 <= len(s) <= 10^5.

Aim for
-------
O(n) time and O(1) extra space: no slicing copies inside a loop.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Compare s[lo] and s[hi] and move both inward while they match. Nothing interesting happens until "
    "the first mismatch.",
    "At a mismatch the deleted character must be s[lo] or s[hi]; you cannot tell which by looking at "
    "these two characters alone (try 'cbbcc').",
    "Write is_pal(lo, hi) that checks s[lo..hi] with two pointers. At the first mismatch return "
    "is_pal(lo + 1, hi) or is_pal(lo, hi - 1).",
]
# <<< HIDE


def almost_palindrome(s: str) -> bool:
    # >>> SOLUTION
    def is_pal(lo: int, hi: int) -> bool:  # is s[lo..hi] (inclusive) a palindrome?
        while lo < hi:
            if s[lo] != s[hi]:
                return False
            lo += 1
            hi -= 1
        return True

    lo, hi = 0, len(s) - 1
    while lo < hi:
        if s[lo] != s[hi]:
            # One deletion allowed: drop the left char or the right char. Each check is O(n),
            # and we branch only once, so the total is still O(n).
            return is_pal(lo + 1, hi) or is_pal(lo, hi - 1)
        lo += 1
        hi -= 1
    return True
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (at most ~2n comparisons after the branch), O(1) extra space.
#   Slicing (s[lo+1:hi+1] == s[lo+1:hi+1][::-1]) is also O(n) but allocates copies; fine in
#   Python practice, but say you know the O(1)-space version.
# The greedy trap: "at a mismatch, skip whichever side makes the next pair match" fails when
#   both skips make the next pair match but only one leads to a palindrome. Trying both
#   branches fixes it and costs only a constant factor.
# Brute force: delete each index and test: O(n^2). Say it, then improve.
# Pointer invariant to state out loud: everything outside [lo, hi] already matches its mirror.
# Follow-ups:
#   * At most k deletions (LeetCode 1216): branching explodes; this becomes DP on
#     (lo, hi) -> min deletions, O(n^2), equivalently n - longest palindromic subsequence.
#   * Ignore case and punctuation (LeetCode 125, py07): skip non-alphanumerics inside the
#     pointer loop.
#   * Return which index to delete: return lo or hi from the successful branch.
# Related: py07 (is_palindrome), alg10-alg13 (more opposite-end pointers), alg90 (count and
# longest palindromic substrings: pointers that expand outwards from a centre).
# <<< HIDE
