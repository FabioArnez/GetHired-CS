"""alg23 · Minimum Remove to Make Valid Parentheses  (medium · 25 min)

Pattern: stack of indices of unmatched openers                      Similar: LeetCode 1249
Why it matters: the "repair" version of alg19. Instead of answering yes/no you must find exactly
which characters are at fault - a stack of indices rather than of characters. It is a common
medium in coding loops because the one-pass solution is short but easy to get subtly wrong.

Problem
-------
`s` contains lowercase letters and the characters '(' and ')'. Delete as few parentheses as
possible so that the result is valid: every ')' closes an earlier unmatched '(' and every '(' is
eventually closed. Letters are never deleted and the remaining characters keep their order.
Return the resulting string. Several answers can be correct; return any one of them (the tests
check validity and length, not a specific string).

Examples
--------
    min_remove_to_make_valid("ab(c)d)")       ->  "ab(c)d"     "ab(cd)" is also accepted
    min_remove_to_make_valid("x(y(z)")        ->  "xy(z)"      "x(yz)" is also accepted
    min_remove_to_make_valid("))((")          ->  ""
    min_remove_to_make_valid("a)b(c)d(")      ->  "ab(c)d"
    min_remove_to_make_valid("")              ->  ""

Constraints
-----------
0 <= len(s) <= 10^5.

Aim for
-------
O(n) time and space. Build the answer with a list and "".join, not by repeated string slicing.
"""

from __future__ import annotations


def min_remove_to_make_valid(s: str) -> str:
    # TODO: your code here
    raise NotImplementedError
