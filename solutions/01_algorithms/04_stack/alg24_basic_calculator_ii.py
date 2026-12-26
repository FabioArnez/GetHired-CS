"""alg24 · Basic Calculator II  (medium · 30 min)

Pattern: single-pass parser with a stack of pending terms           Similar: LeetCode 227
Why it matters: a small parser written live. It checks tokenizing (multi-digit numbers, spaces),
operator precedence without building a tree, and {{the truncating-division trap in Python :: integer division}}. The
"remember the previous operator" trick is reusable for any two-level precedence grammar.

Problem
-------
`s` is an arithmetic expression made of non-negative integers, the operators '+', '-', '*', '/'
and spaces (anywhere). There are no parentheses and no unary minus. Evaluate it with the usual
rules: '*' and '/' bind tighter than '+' and '-', and operators of the same level apply left to
right (8 / 2 / 2 = 2, 2 - 3 - 4 = -5). Division is integer division truncating toward zero
{{(-7 / 2 would be -3, not Python's -4). Return the value as an int. Do not use eval(). :: (-7 / 2 would be -3).}}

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
value fits {{comfortably in a Python int :: in 64 bits}}.

Aim for
-------
O(n) time, one pass over the characters. O(n) space with a stack (O(1) is a nice follow-up).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Split the expression into terms separated by + and -. Each term is a product/quotient chain, and the "
    "answer is the sum of the signed terms.",
    "Scan characters, building the current number digit by digit. When you reach an operator (or the end), "
    "apply the PREVIOUS operator to the number you just finished.",
    "Previous op '+': push num. '-': push -num. {{'*': push stack.pop() * num. '/': push stack.pop() "
    "/ num truncated toward zero (careful: the popped value can be negative, e.g. in 14 - 3/2). :: "
    "'*': replace the top by top * num. '/': replace the top by top / num, which truncates toward "
    "zero by itself.}} Answer: sum(stack).",
]
# <<< HIDE


def calculate(s: str) -> int:
    # >>> SOLUTION
    stack: list[int] = []  # signed terms; the answer is their sum
    num = 0  # the number being read
    op = "+"  # the operator that came BEFORE `num`
    for i, ch in enumerate(s):
        if ch.isdigit():
            num = num * 10 + (ord(ch) - ord("0"))
        # At an operator or at the last character, `num` is complete: apply the previous operator.
        if (not ch.isdigit() and ch != " ") or i == len(s) - 1:
            if op == "+":
                stack.append(num)
            elif op == "-":
                stack.append(-num)
            elif op == "*":
                stack.append(stack.pop() * num)
            else:
                prev = stack.pop()  # may be negative: "14 - 3/2" pushes -3 before dividing by 2
                q = abs(prev) // num
                stack.append(q if prev >= 0 else -q)  # truncate toward zero; num > 0 here
            op, num = ch, 0
    return sum(stack)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time; O(n) space for the stack.
# O(1) space: only the last term can still change, so keep `total` (sum of finished terms) and
#   `last` (the current term). On '+'/'-': total += last; last = +/-num. On '*': last *= num.
#   On '/': last = trunc(last / num). At the end return total + last.
# Why the truncation detail matters here: subtraction pushes -num, so "14 - 3/2" divides -3 by 2.
#   Flooring (-3 // 2 = -2) gives 12; truncating gives -1 and the correct 13.
# Common bugs:
#   * Forgetting to flush the last number (the `i == len(s) - 1` check, or append a sentinel "+").
#   * Treating a space as an operator (resetting num) or skipping the flush when the string ends
#     with spaces.
#   * Evaluating right to left, which breaks 8/2/2 and 2-3-4.
# Follow-ups interviewers ask:
#   * Parentheses (LeetCode 224 / 772)?  Recurse on '(' (return value and position), or push the
#     current (stack, op) state and start a new one; ')' finishes the inner expression.
#   * Unary minus ("-3*-2")?  Treat '-' as unary when it follows an operator or starts the string.
#   * General precedence/associativity?  Shunting-yard to RPN (then alg21) or precedence climbing.
# Related: alg21 (evaluating postfix), alg19 (bracket matching).
# <<< HIDE
