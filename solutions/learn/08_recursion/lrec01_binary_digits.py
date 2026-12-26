"""lrec01 · The Binary Digits of a Number  (easy · 8 min)

Lesson: A function that calls itself: the call stack (learn/08_recursion)
Kind: complete the missing lines. The smaller call is given.

Problem
-------
Return the binary digits of the whole number `n >= 0` as a string, with the most significant digit first and
no leading zeros. The number 0 is written "0".

Binary works like decimal with 2 in place of 10: the last binary digit of `n` is `n % 2`, and the digits in
front of it are the binary digits of `n // 2`.

Examples
--------
    to_binary(0)   ->  "0"
    to_binary(1)   ->  "1"
    to_binary(6)   ->  "110"     (6 // 2 = 3 is "11", and 6 % 2 = 0)
    to_binary(13)  ->  "1101"

Constraints
-----------
0 <= n <= 10^18. Do not use bin(), format() or an f-string to convert: write the recursion.

Aim for
-------
One call for each binary digit: about 60 frames for n = 10^18, far below Python's limit of about 1000.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Part 1: for which values of n is the answer known without a call? There are two, and one test covers both.",
    "The base case is `if n < 2: return str(n)`. With `n == 0` alone as the base case, 1 would come out wrong.",
    "Part 3: by the promise, `rest` holds the digits in front of the last digit. Where does the last digit go?",
    "The one step is `return rest + str(n % 2)`: the digit of this call goes on the right, after the call returns.",
]
# <<< HIDE


def to_binary(n: int) -> str:
    # 1. base case: 0 and 1 are their own binary digits.
    # >>> SOLUTION
    if n < 2:
        return str(n)
    # <<< SOLUTION
    rest = to_binary(n // 2)  # 2. smaller call: the digits of n without its last binary digit
    # 3. one step: put the last binary digit of n where it belongs.
    # >>> SOLUTION
    return rest + str(n % 2)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: one call for each binary digit, about log2(n) of them. The depth is the same number, so the
#   stack stays small for any n you can write down: this is a recursion that Python's limit never troubles.
#   (Each call also builds a new string, so the characters copied add up to about (log2 n)^2 / 2: nothing
#   here, but the same hidden cost as the slice in the lesson.)
# The twist was the order. The calls meet the digits last digit first (n % 2 is the LAST digit), but each call
#   adds its digit after its smaller call has returned, on the way back, so the digits come out first to last.
#   A loop that collects n % 2 while halving n gets them backwards and has to reverse them at the end.
# Why `n < 2` and not `n == 0`: with only 0 as the base case, 1 becomes to_binary(0) + "1" = "01", and every
#   answer starts with a zero that should not be there.
# Python's own version is format(n, "b") or bin(n)[2:].
# <<< HIDE
