// lbits02 · Permissions in One Integer
//
// `perms` is a `uint64_t` here: 64 switches. So 0 <= k <= 63, and there are at most 64 names.
#include "gym.hpp"

uint64_t grant(uint64_t perms, int k) {
    // >>> SOLUTION
    return perms | (1ULL << k);  // set: on, whatever it was
    // <<< SOLUTION
}

uint64_t revoke(uint64_t perms, int k) {
    // >>> SOLUTION
    return perms & ~(1ULL << k);  // clear: ~mask is on everywhere except at k
    // <<< SOLUTION
}

bool allowed(uint64_t perms, int k) {
    // >>> SOLUTION
    return (perms & (1ULL << k)) != 0;  // test: keep only switch k and see whether anything is left
    // <<< SOLUTION
}

vector<string> names_of(uint64_t perms, const vector<string>& names) {
    // >>> SOLUTION
    vector<string> held;
    for (size_t k = 0; k < names.size(); ++k)            // only the switches that have a name
        if ((perms >> k) & 1) held.push_back(names[k]);  // the other way to test: bring switch k to position 0
    return held;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) for the first three functions, O(number of names) for the fourth.
// * 1 << k is an int and has 32 bits, also when the other side has 64. For k = 40 the result is undefined. 1ULL << k
//   or uint64_t{1} << k is the mask you want.
// * A shift by the width of the type or more is undefined, not 0. For uint64_t, k must stay below 64.
// * perms & 1ULL << k != 0 means perms & ((1ULL << k) != 0), because != binds tighter than &. The result is switch 0
//   of perms, whatever k is. Put brackets around perms & mask.
// * bitset<64> has set(k), reset(k) and test(k), and prints as a row of 0 and 1. test throws out_of_range for a k
//   that does not exist, the operator [] does not.
// <<< HIDE
