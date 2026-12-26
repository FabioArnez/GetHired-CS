// alg03 · Valid Anagram
#include "gym.hpp"

bool is_anagram(const string& s, const string& t) {
    // >>> SOLUTION
    if (s.size() != t.size()) return false;
    array<int, 26> counts{};  // the {} sets every counter to 0
    for (char c : s) ++counts[c - 'a'];
    for (char c : t)
        if (--counts[c - 'a'] < 0) return false;  // t has more of this letter than s
    return true;  // same length and no letter too many: no letter is missing either
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space (26 ints).
// * `array<int, 26> counts;` without the {} leaves the numbers uninitialised, and reading them is undefined
//   behaviour.
// * For any byte as input, take 256 counters and cast the index to unsigned char: a plain char may be negative.
// * Sorting needs copies, because the strings are const: O(n log n) time and O(n) space.
// * std::is_permutation answers the question in one call, but it may take O(n^2) comparisons.
// <<< HIDE
