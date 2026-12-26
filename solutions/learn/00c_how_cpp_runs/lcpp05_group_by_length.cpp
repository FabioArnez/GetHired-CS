// lcpp05 · Group Words by Length
#include "gym.hpp"

unordered_map<int, vector<string>> group_by_length(const vector<string>& words) {
    unordered_map<int, vector<string>> groups;
    for (const string& w : words) {
        // >>> SOLUTION
        groups[w.size()].push_back(w);
        // <<< SOLUTION
    }
    return groups;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total length) time on average, because every word is copied once.
// * [] inserts an empty vector for a new key. Here that is exactly what we want.
// * push_back(w) copies the word. If the function owned the words, push_back(std::move(w)) would avoid that.
// * The groups come in no particular order. With map<int, vector<string>> they would be sorted by length.
// <<< HIDE
