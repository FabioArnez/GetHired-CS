"""py07 · String Toolkit  (easy · 10 min)

Skills: str.split / join, slicing [::-1], str.isalnum, Counter, itertools.groupby   Similar: LeetCode 151, 125, 387
Why it matters: string questions are common openers in coding rounds. The idiomatic version
of each is one or two lines; the non-idiomatic version (index loops, += in a loop) is slower,
longer and where the bugs hide.

Problem
-------
  * reverse_words(s: str) -> str
      Words are separated by runs of whitespace. Return the words in reverse order joined by
      single spaces, with no leading or trailing spaces.
  * is_palindrome(s: str) -> bool
      True if s reads the same backwards after lower-casing it and dropping every character
      that is not alphanumeric (str.isalnum). The empty string is a palindrome.
  * first_unique_index(s: str) -> int
      Index of the first character that occurs exactly once in s, or -1.
  * run_length_encode(s: str) -> str
      Replace every maximal run of one repeated character by that character followed by the
      run length, e.g. "aaabccdddd" -> "a3b1c2d4". s contains no digits.
      Build the result with ''.join(...), not with += in a loop.

Examples
--------
    reverse_words("  the sky   is blue ")    ->  "blue is sky the"
    is_palindrome("Never odd or even!")      ->  True
    is_palindrome("ab_a")                    ->  True     ('_' is dropped)
    is_palindrome("abc")                     ->  False
    first_unique_index("swiss")              ->  1        ('w')
    first_unique_index("aabb")               ->  -1
    run_length_encode("aaabccdddd")          ->  "a3b1c2d4"
    run_length_encode("")                    ->  ""

Constraints
-----------
0 <= len(s) <= 10^5, ASCII.

Aim for
-------
O(n) time for each function.
"""

from __future__ import annotations

import itertools
from collections import Counter


def reverse_words(s: str) -> str:
    # TODO: your code here
    raise NotImplementedError


def is_palindrome(s: str) -> bool:
    # TODO: your code here
    raise NotImplementedError


def first_unique_index(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError


def run_length_encode(s: str) -> str:
    # TODO: your code here
    raise NotImplementedError
