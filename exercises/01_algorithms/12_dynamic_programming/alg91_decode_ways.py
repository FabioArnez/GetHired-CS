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
1 <= len(s) <= 10^4, s contains only the digits 0-9. The answer can have thousands of digits
(Python ints do not overflow).

Aim for
-------
O(n) time and O(1) extra space. Trying both piece lengths recursively is exponential, and a
memoised recursion is O(n) but too deep for Python on 10^4 digits.
"""

from __future__ import annotations


def num_decodings(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError
