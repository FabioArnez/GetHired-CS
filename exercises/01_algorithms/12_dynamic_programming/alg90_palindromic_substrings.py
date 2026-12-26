"""alg90 · Palindromic Substrings: Count and Longest  (medium · 25 min)

Pattern: expand around the 2n - 1 centres (interval DP alternative)   Similar: LeetCode 647, 5
Why it matters: palindromes are the textbook interval DP (the state is a substring s[i..j]),
and expanding around centres reaches the same O(n^2) time with O(1) memory and less code.
Presenting both, and explaining why they cost the same time, is what the question tests.

Problem
-------
A substring of `s` is a contiguous, non-empty slice s[i:j] (i < j). It is a palindrome if it
reads the same backwards (characters are compared exactly). Write two functions.

  * count_palindromes(s) -> int
      Return the number of palindromic substrings of s. Substrings at different positions
      count separately, even when they are equal as strings: "aaa" contains three "a", two
      "aa" and one "aaa", so the answer is 6. The empty string gives 0.

  * longest_palindrome(s) -> str
      Return the longest palindromic substring of s. If several have the maximum length,
      return the one that starts first (smallest i). The empty string gives "".

Examples
--------
    count_palindromes("abc")        ->  3        "a", "b", "c"
    count_palindromes("aaa")        ->  6
    count_palindromes("abba")       ->  6        "a", "b", "b", "a", "bb", "abba"
    longest_palindrome("xracecarz") ->  "racecar"
    longest_palindrome("cabbad")    ->  "abba"
    longest_palindrome("abacdc")    ->  "aba"    "cdc" is as long but starts later
    longest_palindrome("abcd")      ->  "a"
    longest_palindrome("")          ->  ""

Constraints
-----------
0 <= len(s) <= 2500, any characters.

Aim for
-------
O(n^2) time and O(1) extra space: expand around each of the 2n - 1 centres. Checking every
substring on its own is O(n^3): a test times both functions on a 2500-character string and
fails it, even when each check compares fast slices (s[i:j] == s[i:j][::-1]). An O(n^2)
table passes the timing test, but uses O(n^2) memory.
"""

from __future__ import annotations


def count_palindromes(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError


def longest_palindrome(s: str) -> str:
    # TODO: your code here
    raise NotImplementedError
