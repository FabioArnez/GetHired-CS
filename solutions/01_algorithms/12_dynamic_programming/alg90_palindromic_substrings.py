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

# >>> HIDE
HINTS = [
    "Every palindrome has a centre: a character (odd length) or the gap between two neighbours "
    "(even length). How many centres does a string of length n have?",
    "From a centre, grow outwards while s[lo] == s[hi]. Each successful step is one more palindrome, "
    "and after the first mismatch no longer substring around that centre can be a palindrome.",
    "Loop over the 2n - 1 centres c with {{lo, hi = c // 2, c // 2 + c % 2 :: lo = c / 2 and hi = c "
    "/ 2 + c % 2 :: lo = c / 2 and hi = c / 2 + c % 2 (as isize: lo goes down to -1)}}. While lo >= "
    "0, hi < n and s[lo] == s[hi]: count one (or remember s[lo:hi + 1] if it is the longest so far), "
    "then lo -= 1 and hi += 1.",
]
# <<< HIDE


def count_palindromes(s: str) -> int:
    # >>> SOLUTION
    n = len(s)
    total = 0
    for c in range(2 * n - 1):  # even c: centred on s[c // 2]; odd c: on the gap after it
        lo, hi = c // 2, c // 2 + c % 2
        while lo >= 0 and hi < n and s[lo] == s[hi]:
            total += 1  # s[lo:hi + 1] is a palindrome: one more ring around this centre
            lo -= 1
            hi += 1
    return total
    # <<< SOLUTION


def longest_palindrome(s: str) -> str:
    # >>> SOLUTION
    n = len(s)
    best_start, best_len = 0, 0
    for c in range(2 * n - 1):
        lo, hi = c // 2, c // 2 + c % 2
        while lo >= 0 and hi < n and s[lo] == s[hi]:
            lo -= 1
            hi += 1
        # The loop stops one step too far on both sides: the palindrome is s[lo + 1:hi].
        length = hi - lo - 1
        if length > best_len:  # strict: on a tie keep the earlier one (centres go left to right)
            best_start, best_len = lo + 1, length
    return s[best_start : best_start + best_len]  # "" when s is empty (the loop never runs)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why 2n - 1 centres: an odd-length palindrome is centred on a character (n choices), an
#   even-length one on the gap between two neighbours (n - 1 choices). Forgetting the even
#   centres is the classic bug: "abba" then gives 4 instead of 6, and "abba" itself is never
#   found. The index trick lo, hi = c // 2, c // 2 + c % 2 covers both in one loop; a helper
#   expand(lo, hi) called as expand(i, i) and expand(i, i + 1) is just as good and easier to read.
#
# Why expanding is correct: s[lo:hi + 1] is a palindrome exactly when s[lo] == s[hi] and the
#   inside s[lo + 1:hi] is a palindrome. So the palindromes around one centre are its first k
#   "rings", and the first mismatch ends that centre. Every palindrome has exactly one centre,
#   so it is counted exactly once.
#
# Ties in longest_palindrome: for a fixed length L, the start index grows with the centre
#   index (start = (c - L + 1) / 2), so scanning centres left to right and replacing the best
#   only on a STRICTLY longer palindrome returns the earliest one.
#
# Complexity: O(n^2) time in the worst case ("aaaa...a": every centre expands to the border),
#   O(1) extra space. On random text most expansions stop after a step or two, so it is close
#   to O(n) in practice. Checking each of the n(n + 1)/2 substrings separately is O(n^3).
#
# The DP-table formulation (same O(n^2) time, but O(n^2) memory):
#     is_pal = [[False] * n for _ in range(n)]
#     for i in range(n - 1, -1, -1):        # i DEcreasing ...
#         for j in range(i, n):             # ... j increasing
#             is_pal[i][j] = s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1])
#   count = the number of True cells; longest = a True cell with the largest j - i.
#   The loop order matters: is_pal[i][j] reads is_pal[i + 1][j - 1], a cell in the NEXT row.
#   With i increasing, that row has not been filled yet and you silently read False. Filling by
#   increasing length (j - i = 0, 1, 2, ...) is the other valid order. Expanding around centres
#   visits the same True cells (plus one failure per centre) and stores none of them.
#
# Manacher's algorithm (follow-up, rarely expected in full): O(n) time. Inside the rightmost
#   palindrome found so far, a centre's radius is at least that of its mirror image, so each
#   expansion starts from there and the right border only ever moves right. Knowing that it
#   exists and this one-sentence idea is usually enough.
#
# Common bugs:
#   * Only odd centres (misses "bb", "abba").
#   * Off-by-one after the while loop: lo and hi have already moved one step too far, so the
#     palindrome is s[lo + 1:hi], of length hi - lo - 1.
#   * `>=` when updating the best: returns the LAST of several longest palindromes.
#   * Building s[lo:hi + 1] inside the loop and comparing it with its reverse: O(n) per check,
#     O(n^3) in total.
#
# Follow-ups interviewers ask:
#   * Longest palindromic SUBSEQUENCE (LeetCode 516)?  Not contiguous, so centres do not help:
#     interval DP L[i][j] = L[i + 1][j - 1] + 2 if s[i] == s[j] else max(L[i + 1][j], L[i][j - 1]),
#     which equals the LCS of s and reversed(s) (alg71).
#   * Fewest cuts so that every piece is a palindrome (LeetCode 132)?  Precompute is_pal (table
#     or centre expansion), then a 1-D DP over prefixes, as in word break (alg72).
#   * Only check whether s itself is (almost) a palindrome?  Two pointers from both ends (alg09).
# Related: alg09 (palindrome check with two pointers), alg71 (2-D DP over two prefixes).
# <<< HIDE
