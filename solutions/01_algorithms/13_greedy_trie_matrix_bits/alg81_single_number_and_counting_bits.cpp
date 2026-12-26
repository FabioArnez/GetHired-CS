// alg81 · Single Number and Counting Bits
//
// `int` has 32 bits, and a negative number is stored in two's complement. No `unordered_map` or `set` in
// `single_number`, and no `popcount`, `__builtin_popcount` or `bitset::count` in `count_bits`.
#include "gym.hpp"

int single_number(const vector<int>& nums) {
    // >>> SOLUTION
    int acc = 0;
    for (int x : nums) acc ^= x;  // x ^ x is 0, in any order: the pairs cancel and the single value stays
    return acc;
    // <<< SOLUTION
}

vector<int> count_bits(int n) {
    // >>> SOLUTION
    vector<int> bits(n + 1);
    for (int i = 1; i <= n; ++i) bits[i] = bits[i >> 1] + (i & 1);  // i >> 1 is i without its last bit
    return bits;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for both. O(1) space for single_number, O(n) for the output of count_bits.
// * Precedence: + binds tighter than &, so bits[i >> 1] + i & 1 means (bits[i >> 1] + i) & 1. The same trap:
//   x & 1 == 0 means x & (1 == 0). Put the brackets.
// * ^ works bit by bit, so it cannot overflow and the sign needs no special care.
// * As one call: accumulate(nums.begin(), nums.end(), 0, bit_xor<int>()).
// * In production, use popcount from <bit> (C++20). It takes unsigned types only, and with the right compiler flags it
//   becomes one machine instruction.
// <<< HIDE
