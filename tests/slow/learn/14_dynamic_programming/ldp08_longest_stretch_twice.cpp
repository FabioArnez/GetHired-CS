// ldp08 · The Longest Stretch That Occurs Twice
#include "gym.hpp"

int longest_repeat(const string& s) {
    int n = ssize(s), best = 0;
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {  // for every two starts, compares letter by letter from the beginning
            int length = 0;
            while (j + length < n && s[i + length] == s[j + length]) ++length;
            best = max(best, length);
        }
    }
    return best;
}
