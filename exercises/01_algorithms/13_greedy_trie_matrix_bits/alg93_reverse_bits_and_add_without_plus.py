"""alg93 · Reverse Bits and Add Without Plus  (medium · 20 min)

Pattern: fixed-width bit manipulation (masks, shifts, XOR + carry)   Similar: LeetCode 190, 371
Why it matters: Python ints are unbounded, so 32-bit behaviour (wrap-around, two's complement,
the sign bit) has to be simulated with masks. These two short problems check that you can
reason at the bit level; the same masking appears when packing quantised weights into bytes,
writing hash functions, or porting C and CUDA integer code to Python.

Problem
-------
Write two functions.

  * reverse_bits(n) -> int
      n is an unsigned 32-bit integer (0 <= n < 2**32). Write n in binary with exactly 32
      digits (leading zeros included), reverse that sequence of digits, and return the
      unsigned value it represents (so 0 <= result < 2**32 as well).

  * add(a, b) -> int
      a and b are signed 32-bit integers (-2**31 <= a, b < 2**31), and so is their sum.
      Return a + b WITHOUT the arithmetic operators + and - (neither binary a + b, a - b nor
      augmented += and -=) and without sum(). Build the sum from bitwise operators
      (&, |, ^, ~, <<, >>); comparisons are fine, and so is unary minus (-x), although you do
      not need it. A test reads the source of `add` and fails if it finds a forbidden
      operator; the rule applies to any helper you write too, but only `add` is checked.

Examples
--------
    reverse_bits(1)                ->  2147483648   0...001  ->  100...0  (2**31)
    reverse_bits(6)                ->  1610612736   0...0110 ->  0110...0 (2**30 + 2**29)
    reverse_bits(4294967295)       ->  4294967295   all 32 bits set
    add(2, 3)                      ->  5
    add(-7, 4)                     ->  -3
    add(-1, -1)                    ->  -2
    add(2147483647, -2147483648)   ->  -1

Constraints
-----------
As above: n is unsigned 32-bit; a, b and a + b are signed 32-bit.

Aim for
-------
reverse_bits: exactly 32 shift-and-OR steps, O(1) space (mention the O(log 32) swap-halves trick).
add: at most 32 rounds of XOR / AND / shift, O(1) space.
"""

from __future__ import annotations


def reverse_bits(n: int) -> int:
    # TODO: your code here
    raise NotImplementedError


def add(a: int, b: int) -> int:
    # TODO: your code here
    raise NotImplementedError
