// ldp04 · Plank Mixes for a Path
//
// The counts need more than 32 bits, so they are `long long`. The tests stay below 2^63.
#include "gym.hpp"

long long count_mixes(const vector<int>& lengths, int n) {
    // >>> SOLUTION
    vector<long long> ways(n + 1);  // ways[c]: mixes of the plank lengths handled so far that cover exactly c
    ways[0] = 1;                    // the empty path: one mix, no planks
    for (int plank : lengths)       // plank lengths outside: a mix is built one length after the other
        for (int c = plank; c <= n; ++c)
            ways[c] += ways[c - plank];  // upwards: ways[c - plank] may already contain this length
    return ways[n];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(lengths) * n) time, O(n) space.
// * The cells must be long long too, not only the return type. A vector<int> would overflow inside, and the wrong
//   number would then be converted without a complaint.
// * vector<long long> ways(n + 1) has n + 1 cells with 0. ways{n + 1} with curly brackets is a vector with one cell
//   that holds n + 1.
// * The loop over c starts at the plank length, so c - plank is never negative, and a plank longer than the path is
//   skipped without a test.
// * Even 64 bits have a limit: with 30 plank lengths and n = 5000 the count can have more than 40 digits.
// <<< HIDE
