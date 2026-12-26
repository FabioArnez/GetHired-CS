// alg17 · Minimum Window Substring
#include "gym.hpp"

string min_window(const string& s, const string& t) {
    int best_start = 0, best_len = INT_MAX;
    for (int left = 0; left < ssize(s); ++left) {  // starts again from every left edge
        array<int, 256> need{};
        for (unsigned char c : t) ++need[c];
        int missing = t.size();
        for (int right = left; right < ssize(s); ++right) {
            if (need[static_cast<unsigned char>(s[right])]-- > 0) --missing;
            if (missing > 0) continue;
            if (right - left + 1 < best_len) {
                best_start = left;
                best_len = right - left + 1;
            }
            break;
        }
    }
    return best_len == INT_MAX ? "" : s.substr(best_start, best_len);
}
