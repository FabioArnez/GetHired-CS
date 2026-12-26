// alg16 · Longest Repeating Character Replacement
#include "gym.hpp"

int character_replacement(const string& s, int k) {
    // >>> SOLUTION
    array<int, 26> count{};  // letter -> occurrences inside the window s[left..right]
    int left = 0, best = 0;
    for (int right = 0; right < ssize(s); ++right) {
        ++count[s[right] - 'A'];
        // The window needs (length - most frequent count) changes.
        while (right - left + 1 - *max_element(count.begin(), count.end()) > k) {
            --count[s[left] - 'A'];
            ++left;
        }
        best = max(best, right - left + 1);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(26 n) time, O(26) space.
// * max_element returns an iterator, hence the *. On an empty range it returns end(), which must not be read; an
//   array of 26 is never empty.
// * Keep the window arithmetic in int. With size_t, a difference that should be negative becomes a huge number, and
//   the comparison with k is wrong without any warning at run time.
// * `array<int, 26> count;` without the {} starts with whatever was in memory: undefined behaviour when read.
// * An unordered_map<char, int> does the same job many times slower: for a small, known alphabet use an array.
// <<< HIDE
