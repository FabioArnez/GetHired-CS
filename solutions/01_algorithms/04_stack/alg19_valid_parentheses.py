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

# >>> HIDE
HINTS = [
    "Which opener must a closer match? Not any earlier opener: the most recent one that is still open.",
    "'Most recent first' is last-in, first-out: push openers on a stack.",
    "On a closer: the stack must be non-empty and its top must be the matching opener, then pop. At "
    "the end the stack must be empty. {{A dict {')': '(', ']': '[', '}': '{'} keeps it short. :: A "
    "map from closer to opener keeps it short. :: A match from closer to opener keeps it short, and "
    "stack.pop() == Some(opener) checks both conditions at once.}}",
]
# <<< HIDE


def is_valid(s: str) -> bool:
    # >>> SOLUTION
    match = {")": "(", "]": "[", "}": "{"}  # closer -> its opener
    stack: list[str] = []
    for ch in s:
        if ch in match:
            # A closer needs an open bracket of the same type on top of the stack.
            if not stack or stack[-1] != match[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)
    return not stack  # leftover openers were never closed
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space in the worst case ("((((...").
# Common bugs:
#   * Forgetting the final `return not stack` ("((" must be False).
#   * Calling stack.pop() / stack[-1] on an empty stack (")" must be False, not an IndexError).
#   * Counting each bracket type separately: counts alone accept "([)]", which is not nested.
# Follow-ups interviewers ask:
#   * Only one bracket type?  A single counter suffices (never negative, zero at the end): O(1) space.
#   * Return the index of the first error?  Return i on a bad closer; the bottom of the stack
#     (store indices) for an unclosed opener.
#   * Minimum insertions/removals to fix the string?  See alg23.
#   * Letters mixed in?  Skip non-bracket characters.
# Related: alg23 (repair instead of check), alg21 and alg24 (stacks for expression evaluation).
# <<< HIDE
