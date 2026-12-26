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


def to_binary(n: int) -> str:
    # 1. base case: 0 and 1 are their own binary digits.
    # TODO: your code here
    raise NotImplementedError
    rest = to_binary(n // 2)  # 2. smaller call: the digits of n without its last binary digit
    # 3. one step: put the last binary digit of n where it belongs.
    # TODO: your code here
    raise NotImplementedError
