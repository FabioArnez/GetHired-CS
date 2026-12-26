// alg15 · Longest Substring Without Repeating Characters
//
// Every character in the tests is ASCII here, so one char is one character.
#include "gym.hpp"

int length_of_longest_substring(const string& s) {
    // >>> SOLUTION
    array<int, 256> last;  // character -> the last index where we saw it
    last.fill(-1);
    int left = 0, best = 0;  // invariant: s[left..right] has no repeated character
    for (int right = 0; right < ssize(s); ++right) {
        int& seen = last[static_cast<unsigned char>(s[right])];
        if (seen >= left) left = seen + 1;  // only a copy inside the window matters
        seen = right;
        best = max(best, right - left + 1);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space (256 slots).
// * A std::string holds bytes. In UTF-8 a character outside ASCII takes 2 to 4 of them, so for such text you would
//   have to decode first. Say that you assume ASCII.
// * char may be signed, so s[right] can be negative as an index: cast to unsigned char.
// * An array of 256 ints is much faster than an unordered_map<char, int>.
// <<< HIDE
