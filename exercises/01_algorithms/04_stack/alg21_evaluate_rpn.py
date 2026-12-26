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

Division truncates toward zero, as in C or Java: 7 / 2 = 3 and 7 / -2 = -3. Note that Python's
`//` floors instead (7 // -2 == -4), so it is not the same thing for negative results.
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


def eval_rpn(tokens: list[str]) -> int:
    # TODO: your code here
    raise NotImplementedError
