// alg16 · Longest Repeating Character Replacement
#include "gym.hpp"

int character_replacement(const string& s, int k) {
    int best = 0;
    for (int left = 0; left < ssize(s); ++left) {  // starts again from every left edge
        array<int, 26> count{};
        int most = 0;
        for (int right = left; right < ssize(s); ++right) {
            most = max(most, ++count[s[right] - 'A']);
            if (right - left + 1 - most > k) break;
            best = max(best, right - left + 1);
        }
    }
    return best;
}
