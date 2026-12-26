// alg93 · Reverse Bits and Add Without Plus
//
// `reverse_bits` works on `uint32_t`. In `add`, signed shifts and overflow are traps: do the bit work on `uint32_t`
// and convert at the end. Neither `+`, `-`, `+=`, `-=`, `++` nor a library function that adds may appear in `add`.
#include "gym.hpp"

uint32_t reverse_bits(uint32_t n) {
    // >>> SOLUTION
    uint32_t result = 0;
    for (int i = 0; i < 32; ++i) {  // exactly 32: leading zeros of n become trailing zeros of the result
        result = (result << 1) | (n & 1);
        n >>= 1;
    }
    return result;
    // <<< SOLUTION
}

int add(int a, int b) {
    // >>> SOLUTION
    uint32_t x = a, y = b;  // two's complement patterns
    while (y != 0) {        // y holds the carries that still have to be added
        uint32_t carry = (x & y) << 1;
        x ^= y;  // the sum of every position, ignoring carries
        y = carry;
    }
    return static_cast<int>(x);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(32) for both, O(1) space.
// * Unsigned arithmetic wraps by definition, and a shift simply drops the bits that fall off. Signed overflow is
//   undefined behaviour, and the compiler may use that to remove your check for it.
// * No mask is needed: uint32_t has exactly 32 bits. Since C++20, signed integers are two's complement by definition,
//   so the conversion back is well defined.
// * >> on a negative int copies the sign bit; on an unsigned value it brings in zeros.
// * Useful since C++20, in <bit>: popcount, countl_zero, countr_zero, has_single_bit.
// <<< HIDE
