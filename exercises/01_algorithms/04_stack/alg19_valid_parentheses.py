"""alg19 · Valid Parentheses  (easy · 10 min)

Pattern: stack of open brackets                                     Similar: LeetCode 20
Why it matters: the "hello world" of stacks. Anything nested - brackets, HTML/XML tags, JSON,
function calls in a parser, nested spans in a tokenizer - is checked by pushing openers and
popping on closers. Expect it as a warm-up; the bar is a bug-free answer in a few minutes.

Problem
-------
`s` contains only the characters '(', ')', '[', ']', '{' and '}'. Return True if the brackets are
balanced and properly nested: every closer matches the most recent unmatched opener of the same
type, and no opener is left unmatched at the end. The empty string is valid.

Examples
--------
    is_valid("()[]{}")  ->  True
    is_valid("{[]}")    ->  True
    is_valid("(]")      ->  False     wrong type
    is_valid("([)]")    ->  False     crossed, not nested
    is_valid("((")      ->  False     unclosed
    is_valid("")        ->  True

Constraints
-----------
0 <= len(s) <= 10^5.

Aim for
-------
O(n) time, O(n) extra space, one pass, no recursion (nesting can be 10^5 deep).
"""

from __future__ import annotations


def is_valid(s: str) -> bool:
    # TODO: your code here
    raise NotImplementedError
