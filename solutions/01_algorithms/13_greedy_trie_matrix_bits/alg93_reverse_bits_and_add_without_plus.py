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

# >>> HIDE
HINTS = [
    "reverse_bits: read n's lowest bit with n & 1 and then shift n right by one. Where must that bit go "
    "in the result, and how many times do you repeat (careful with leading zeros)?",
    "reverse_bits: exactly 32 times: result = (result << 1) | (n & 1); n >>= 1. The bit you read first "
    "ends up in the highest position.",
    "add: a ^ b adds every position without carrying; (a & b) << 1 are the carries. Repeat with those two "
    "numbers until there is no carry left.",
    "{{add: a negative Python int has infinitely many 1 bits, so the carry never runs out. Mask "
    "everything with & 0xFFFFFFFF, and at the end turn a pattern x >= 2**31 back into a negative int "
    "with ~(x ^ 0xFFFFFFFF). :: add: do the work on uint32_t, where a shift may push a bit off the "
    "top: the carry then runs out after 32 rounds at most. Convert to int at the end. :: add: do the "
    "work on u32 (a as u32 keeps the bits): << drops the bits that go off the top, so the carry runs "
    "out after 32 rounds at most. Convert with as i32 at the end.}}",
]
# <<< HIDE


def reverse_bits(n: int) -> int:
    # >>> SOLUTION
    result = 0
    for _ in range(32):  # exactly 32: n's leading zeros must become the result's trailing zeros
        result = (result << 1) | (n & 1)  # append n's lowest bit to the right of the result
        n >>= 1
    return result
    # <<< SOLUTION


def add(a: int, b: int) -> int:
    # >>> SOLUTION
    mask = 0xFFFFFFFF  # 32 ones: keep only the low 32 bits, like a C uint32_t
    a &= mask  # a negative a becomes its two's-complement pattern, e.g. -1 -> 0xFFFFFFFF
    b &= mask
    while b:  # b holds the carries that still have to be added
        carry = ((a & b) << 1) & mask  # where both have a 1, a carry goes to the next bit up
        a ^= b  # the sum of every position, ignoring carries
        b = carry
    # a is the 32-bit pattern of the sum; bit 31 set means negative in two's complement.
    # a ^ mask flips the low 32 bits, then ~ flips all bits, including Python's infinitely many
    # sign bits: together they give a - 2**32, the negative value of that pattern.
    return a if a < 0x80000000 else ~(a ^ mask)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# reverse_bits
#   Complexity: 32 iterations, O(1) space. Looping `while n:` instead of exactly 32 times is
#   the classic bug: it drops the leading zeros, so reverse_bits(1) returns 1 instead of 2**31.
#   A string version for checking your answer: int(f"{n:032b}"[::-1], 2). Fine to mention, but
#   the interviewer wants the bit loop.
#   Swap-halves version, log2(32) = 5 steps: swap the two 16-bit halves, then the two bytes in
#   each half, then the nibbles in each byte, then bit pairs, then single bits:
#       n = (n >> 16) | ((n & 0x0000FFFF) << 16)
#       n = ((n & 0xFF00FF00) >> 8) | ((n & 0x00FF00FF) << 8)
#       n = ((n & 0xF0F0F0F0) >> 4) | ((n & 0x0F0F0F0F) << 4)
#       n = ((n & 0xCCCCCCCC) >> 2) | ((n & 0x33333333) << 2)
#       n = ((n & 0xAAAAAAAA) >> 1) | ((n & 0x55555555) << 1)
#   Follow-up "it is called millions of times": precompute the reversal of all 256 byte values
#   once, then reverse each of the 4 bytes by table lookup and place them in the opposite order.
#
# add
#   Why it works: in binary, a + b == (a ^ b) + ((a & b) << 1). XOR adds each position without
#   a carry, AND finds the positions that produce one, and the shift moves each carry to the
#   position it is added to. Repeat until the carry is 0.
#   Why it stops: a & b keeps only bits of b, and << 1 moves them up, so the lowest set bit of
#   the new carry is strictly higher than the lowest set bit of the old one. With the 32-bit
#   mask a carry out of bit 31 is dropped, so after at most 32 rounds the carry is 0.
#   Without the mask, adding numbers of opposite sign loops forever in Python: -1 is ...1111
#   with infinitely many 1 bits, so the carry keeps moving left and never falls off the end.
#   Two's complement in Python: ints behave as if they had infinitely many sign bits (x >= 0 is
#   ...000x, x < 0 is ...111x). x & 0xFFFFFFFF gives the 32-bit pattern a C int32 would hold;
#   a pattern p with bit 31 set means p - 2**32, which is ~(p ^ 0xFFFFFFFF) bit by bit.
#   In C or Java the same loop needs no mask: the fixed-width word drops the overflow for you.
#   Subtraction without '-': a - b == add(a, add(~b, 1)), because -b == ~b + 1 in two's
#   complement.
#
# Follow-ups interviewers ask:
#   * Count the 1 bits (LeetCode 191)?  n & (n - 1) clears the lowest set bit; repeat until 0,
#     or use n.bit_count() (Python 3.10+). See alg81.
#   * Is n a power of two?  n > 0 and n & (n - 1) == 0.
#   * Multiply without '*'?  Shift-and-add over the bits of one factor (the "Russian peasant"
#     method), reusing add.
# Related: alg81 (XOR tricks and counting bits).
# <<< HIDE
