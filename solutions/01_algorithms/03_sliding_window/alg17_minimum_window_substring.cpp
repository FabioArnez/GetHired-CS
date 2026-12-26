// alg17 · Minimum Window Substring
//
// Every character in the tests is ASCII, so one `char` is one character.
#include "gym.hpp"

string min_window(const string& s, const string& t) {
    // >>> SOLUTION
    array<int, 256> need{};  // how many more of each character the window needs (negative = surplus)
    for (unsigned char c : t) ++need[c];
    int missing = t.size();  // characters of t that the window still lacks
    int left = 0, best_start = 0, best_len = INT_MAX;
    for (int right = 0; right < ssize(s); ++right) {
        int& entering = need[static_cast<unsigned char>(s[right])];
        if (entering > 0) --missing;  // this copy was needed
        --entering;
        while (missing == 0) {  // the window s[left..right] is valid: record it, then try to shrink it
            if (right - left + 1 < best_len) {
                best_start = left;
                best_len = right - left + 1;
            }
            int& leaving = need[static_cast<unsigned char>(s[left])];
            ++leaving;
            if (leaving > 0) ++missing;  // we dropped a copy that the window needed
            ++left;
        }
    }
    return best_len == INT_MAX ? "" : s.substr(best_start, best_len);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(s) + len(t)) time, O(1) space (256 counters).
// * Store start and length, and call substr once at the end. A substr in the loop copies up to n characters each
//   time.
// * char may be signed: need[s[right]] with a negative char reads in front of the array. Cast to unsigned char.
// * A reference into the array is safe, because an array never moves. A reference to an element of a vector is lost
//   when the vector grows.
// * To avoid the copy at the end too, return a string_view. It points into s, so it is only valid as long as s lives:
//   with a temporary as the argument it dangles.
// <<< HIDE
