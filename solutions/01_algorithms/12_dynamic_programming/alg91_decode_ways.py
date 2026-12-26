"""alg91 · Decode Ways  (medium · 20 min)

Pattern: 1-D DP over prefixes (climbing stairs with validity checks)   Similar: LeetCode 91
Why it matters: the recurrence takes two lines; the zeros are the whole problem. It checks
that you list the edge cases before coding ("0", "10", "30", "100") and roll the table into
two variables. Summing over every segmentation of a sequence is also the shape of the forward
algorithm behind HMMs and the CTC loss.

Problem
-------
A word in capital letters is encoded as digits with A -> "1", B -> "2", ..., Z -> "26", and
the codes are written one after another with no separators. Given a non-empty string `s` of
digits, return the number of ways to cut it into consecutive pieces such that every piece is
one of the 26 codes "1", "2", ..., "26". No code has a leading zero, so "0" and "06" are not
codes. Return 0 if no way exists.

Examples
--------
    num_decodings("17")     ->  2      "1" "7" (AG) or "17" (Q)
    num_decodings("125")    ->  3      "1" "2" "5", "12" "5", "1" "25"
    num_decodings("2611")   ->  4      "2" "6" "1" "1", "26" "1" "1", "2" "6" "11", "26" "11"
    num_decodings("2101")   ->  1      "2" "10" "1"
    num_decodings("06")     ->  0      no code starts with 0
    num_decodings("30")     ->  0      "30" is too large and "0" alone is not a code

Constraints
-----------
1 <= len(s) <= 10^4, s contains only the digits 0-9. {{The answer can have thousands of digits
(Python ints do not overflow). :: The answer fits
in 64 bits.}}

Aim for
-------
O(n) time and O(1) extra space. Trying both piece lengths recursively is exponential, and a
memoised recursion is O(n) but {{too deep for Python :: very deep}} on 10^4 digits.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Look at the LAST piece of a way to cut the prefix s[:i]: it is either the single digit "
    "s[i - 1] or the two digits s[i - 2:i].",
    "ways(i) = ways(i - 1) if s[i - 1] != '0' (else 0), plus ways(i - 2) if 10 <= the number s[i - "
    "2:i] <= 26. ways(0) = 1: the empty prefix has exactly one cut (no pieces). The lower bound 10 "
    "also rejects '06'.",
    "ways(i) reads only ways(i - 1) and ways(i - 2): keep two variables, as in climbing stairs (alg67). "
    "Check '10' -> 1, '100' -> 0 and '27' -> 1 before you run the tests.",
]
# <<< HIDE


def num_decodings(s: str) -> int:
    # >>> SOLUTION
    # Before reading s[i]: prev1 = ways(i) = cuts of s[:i], prev2 = ways(i - 1).
    prev2, prev1 = 0, 1  # ways(0) = 1 (empty prefix); prev2 is a dummy, only read for i >= 1
    for i, ch in enumerate(s):
        cur = prev1 if ch != "0" else 0  # last piece = s[i] alone; a lone "0" is not a code
        if i > 0 and 10 <= int(s[i - 1 : i + 1]) <= 26:  # last piece = s[i-1:i+1]; rejects "06"
            cur += prev2
        prev2, prev1 = prev1, cur
    return prev1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The DP recipe:
#   state       ways(i) = number of ways to cut the prefix s[:i] into codes
#   transition  ways(i) = [s[i-1] != "0"] * ways(i-1) + [10 <= int(s[i-2:i]) <= 26] * ways(i-2)
#   base case   ways(0) = 1 (the empty prefix has one cut: no pieces)
#   order       i increasing; answer ways(n)
# Without the two checks this is exactly climbing stairs (alg67): steps of one or two digits.
#
# Zeros are the whole difficulty. Say the cases out loud before coding:
#   * "0" is never a piece on its own, so every 0 must be glued to a 1 or a 2 in front of it:
#     "10" and "20" work; "30", "00" and a leading "0" make the answer 0.
#   * A two-digit piece cannot start with 0. int("06") == 6, so the check 1 <= int(piece) <= 26
#     would wrongly accept it: the lower bound must be 10.
#   * Once the count hits 0 it stays 0 ("1001" dies at the second 0); you may return early
#     when both variables are 0.
#
# Complexity: O(n) steps, O(1) variables. The answer itself can be huge: for "111...1" it is
#   the Fibonacci number F(n + 1), about 0.21 * n decimal digits, so the big-int additions
#   are not really O(1) each (irrelevant at n = 10^4).
#
# Common bugs:
#   * ways(0) = 0 instead of 1, or initialising from s[0] and then mishandling s = "0".
#   * Accepting "0" as a single piece, or "06" as a two-digit piece.
#   * Top-down recursion with @cache on 10^4 digits: RecursionError (see the notes of alg68).
#
# Follow-ups interviewers ask:
#   * A '*' wildcard that stands for any digit 1-9 (LeetCode 639)?  The same two terms, each
#     multiplied by how many codes the pattern allows ("*" alone: 9; "1*": 9; "2*": 6;
#     "**": 15), with the answer modulo 10^9 + 7.
#   * Answer modulo 10^9 + 7?  Reduce cur after every step. In C++ or Java it would overflow
#     otherwise; in Python it only keeps the numbers small and the additions fast.
#   * List the decodings themselves?  Backtracking over the same two choices (like alg66,
#     letter combinations); the output can be exponential in n, so no DP beats its size.
# Related: alg67 (climbing stairs), alg72 (word break: the same prefix DP with a dictionary).
# <<< HIDE
