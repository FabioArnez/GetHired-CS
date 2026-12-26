"""alg24 · Basic Calculator II  (medium · 30 min)

Pattern: single-pass parser with a stack of pending terms           Similar: LeetCode 227
Why it matters: a small parser written live. It checks tokenizing (multi-digit numbers, spaces),
operator precedence without building a tree, and the truncating-division trap in Python. The
"remember the previous operator" trick is reusable for any two-level precedence grammar.

Problem
-------
`s` is an arithmetic expression made of non-negative integers, the operators '+', '-', '*', '/'
and spaces (anywhere). There are no parentheses and no unary minus. Evaluate it with the usual
rules: '*' and '/' bind tighter than '+' and '-', and operators of the same level apply left to
right (8 / 2 / 2 = 2, 2 - 3 - 4 = -5). Division is integer division truncating toward zero
(-7 / 2 would be -3, not Python's -4). Return the value as an int. Do not use eval().

Examples
--------
    calculate("3+2*2")         ->  7
    calculate(" 3/2 ")         ->  1
    calculate(" 3+5 / 2 ")     ->  5
    calculate("14 - 3/2")      ->  13
    calculate("2*3-7/2*4")     ->  -6      6 - (7/2)*4 = 6 - 12

Constraints
-----------
1 <= len(s) <= 3 * 10^5. The expression is valid, never divides by zero, and every intermediate
value fits comfortably in a Python int.

Aim for
-------
O(n) time, one pass over the characters. O(n) space with a stack (O(1) is a nice follow-up).
"""

from __future__ import annotations


def calculate(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError
