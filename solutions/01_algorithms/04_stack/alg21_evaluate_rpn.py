"""alg21 · Evaluate Reverse Polish Notation  (medium · 20 min)

Pattern: operand stack                                              Similar: LeetCode 150
Why it matters: postfix evaluation is how stack machines, calculators and many interpreters run
expressions (the tree is already flattened for you). It also checks two details people get
wrong under time pressure: operand order for '-' and '/', and integer division semantics.

Problem
-------
`tokens` is an arithmetic expression in Reverse Polish (postfix) notation: each token is either
an integer (possibly negative, e.g. "-11") or one of the operators "+", "-", "*", "/". An operator
applies to the two values produced just before it: "a b -" means a - b. Return the value of the
expression as an int.

Division truncates toward zero, as in C or Java: 7 / 2 = 3 and 7 / -2 = -3. {{Note that Python's
`//` floors instead (7 // -2 == -4), so it is not the same thing for negative results. :: The `/` of integers
does just that.}}
Values can grow beyond 2**63; the result must be exact.

Examples
--------
    eval_rpn(["2", "1", "+", "3", "*"])          ->  9      (2 + 1) * 3
    eval_rpn(["4", "13", "5", "/", "+"])         ->  6      4 + 13 / 5 = 4 + 2
    eval_rpn(["3", "5", "-"])                    ->  -2     3 - 5, not 5 - 3
    eval_rpn(["7", "-2", "/"])                   ->  -3     truncated toward zero
    eval_rpn(["42"])                             ->  42

Constraints
-----------
1 <= len(tokens) <= 10^4. The expression is valid and never divides by zero.

Aim for
-------
O(n) time and space, one pass.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Read tokens left to right. A number cannot be used yet: park it. An operator needs the two most "
    "recently parked values.",
    "Push numbers on a stack. On an operator pop b (the top) first, then a, and push a <op> b. The order "
    "matters for '-' and '/'.",
    "{{For truncating division stay in integers: q = abs(a) // abs(b), then negate q when a and b "
    "have opposite signs. int(a / b) goes through a float and is wrong for large values. :: Division "
    "of two integers with / already truncates toward zero, which is what the problem asks for.}}",
]
# <<< HIDE


def eval_rpn(tokens: list[str]) -> int:
    # >>> SOLUTION
    stack: list[int] = []
    for tok in tokens:
        if tok in ("+", "-", "*", "/"):
            b = stack.pop()  # right operand is on top
            a = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            else:
                q = abs(a) // abs(b)  # exact integer division of the magnitudes...
                stack.append(q if (a < 0) == (b < 0) else -q)  # ...then the sign: truncation toward 0
        else:
            stack.append(int(tok))  # handles "-11" too; do not test tok.isdigit()
    return stack[0]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space for the stack.
# Truncating division, three ways:
#   * q = abs(a) // abs(b), negate if the signs differ (above): exact for any Python int.
#   * int(a / b): short, fine for values below 2**53, silently wrong beyond (float rounding).
#   * -(-a // b) tricks: correct but hard to read; say which one you use and why.
# Common bugs:
#   * Popping in the wrong order: "3 5 -" must be 3 - 5 = -2.
#   * Using // (floors): "7 -2 /" gives -4 instead of -3.
#   * Detecting numbers with tok.isdigit(): "-11" is a number but not all digits, and "-" alone is
#     an operator. Check for operators first, as above.
# Follow-ups interviewers ask:
#   * Convert infix to RPN?  Dijkstra's shunting-yard algorithm: an operator stack that pops while
#     the top has higher or equal precedence (for left-associative operators).
#   * Evaluate infix directly?  alg24 (no parentheses); with parentheses: a stack per nesting level
#     or recursive descent.
#   * Add unary operators or functions (e.g. "neg", "max")?  Pop as many operands as the arity.
# Related: alg24 (the same stack, infix input).
# <<< HIDE
