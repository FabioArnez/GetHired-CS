// lgreedy02 · Pieces Without Shared Letters
#include "gym.hpp"

vector<int> piece_lengths(const string& s) {
    vector<int> lengths;
    int start = 0, reach = 0;
    for (int i = 0; i < ssize(s); ++i) {
        reach = max(reach, int(s.rfind(s[i])));  // searches the string again for every character
        if (i == reach) {
            lengths.push_back(i - start + 1);
            start = i + 1;
        }
    }
    return lengths;
}
