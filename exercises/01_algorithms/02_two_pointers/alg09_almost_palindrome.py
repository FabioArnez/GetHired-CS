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


def almost_palindrome(s: str) -> bool:
    # TODO: your code here
    raise NotImplementedError
