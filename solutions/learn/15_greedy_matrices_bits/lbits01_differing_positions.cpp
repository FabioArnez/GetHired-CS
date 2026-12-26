// lbits01 · In How Many Positions Do Two Rows Differ?
//
// `a` and `b` are `uint64_t` here: whole numbers from 0 to 2^64 - 1, 64 switches each.
#include "gym.hpp"

int differing_positions(uint64_t a, uint64_t b) {
    uint64_t diff;
    // 1. mark the positions that differ: a switch of `diff` is on exactly where a and b disagree
    // >>> SOLUTION
    diff = a ^ b;
    // <<< SOLUTION
    int count = 0;
    while (diff != 0) {  // 2. one round for each switch of `diff` that is on
        // 3. switch off the lowest switch of `diff` that is on
        // >>> SOLUTION
        diff = diff & (diff - 1);
        // <<< SOLUTION
        ++count;
    }
    return count;
}

// >>> HIDE
// Notes
// -----
// Complexity: one round per differing position, at most 64. O(1) space.
// * In one line since C++20: popcount(a ^ b), from <bit>. It takes unsigned types only. Say that you know it, then
//   write the loop.
// * The types are unsigned on purpose. With a signed type, diff - 1 overflows for the smallest number, and that is
//   undefined behaviour.
// * a ^ b != 0 means a ^ (b != 0) in C++, because != binds tighter than ^, & and |. Put the brackets.
// * For int parameters, convert first: unsigned diff = a ^ b;. A shift loop on a negative int would never reach 0,
//   because >> brings in copies of the sign bit.
// <<< HIDE
