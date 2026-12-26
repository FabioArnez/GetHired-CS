// lintv04 · The First Slot Free for Both
//
// Each slot is a vector of two values, start and end, and so is the answer. `None` is `nullopt`.
#include "gym.hpp"

optional<vector<int>> first_common_slot(const vector<vector<int>>& free_a, const vector<vector<int>>& free_b, int d) {
    // >>> SOLUTION
    size_t i = 0, j = 0;  // the current slot of each list
    while (i < free_a.size() && j < free_b.size()) {
        const auto &a = free_a[i], &b = free_b[j];
        int begin = max(a[0], b[0]);   // the time both are free begins at the later start
        int finish = min(a[1], b[1]);  // and is over at the earlier end
        if (finish - begin >= d) return vector{begin, begin + d};  // negative when the slots do not overlap at all
        if (a[1] <= b[1]) ++i;  // drop the slot that ends first: no later slot of the other list can reach it
        else ++j;
    }
    return nullopt;  // one list has run out: no slot is left to pair with
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m + n) time, O(1) extra space.
// * return {begin, begin + d}; does not compile here: the braces are read as arguments for the optional, and it has no
//   constructor for two numbers. vector{begin, begin + d} makes the vector first.
// * In const auto &a = .., &b = ..; each name needs its own &. const auto& a = x, b = y; makes b a copy.
// * finish - begin is an int and may be negative. With unsigned times it would become a huge number, and the test
//   would pass.
// * An empty optional is one of three ways to say "no answer". Others are an empty vector, or bool with an output
//   parameter. The optional cannot be overlooked as easily.
// <<< HIDE
