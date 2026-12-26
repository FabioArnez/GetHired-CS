// alg04 · Group Anagrams
#include "gym.hpp"

vector<vector<string>> group_anagrams(const vector<string>& words) {
    // >>> SOLUTION
    unordered_map<string, vector<string>> groups;
    for (const string& w : words) {
        string key(26, '\0');
        for (char c : w) ++key[c - 'a'];  // 26 counters in a string: a key that unordered_map can hash
        groups[key].push_back(w);
    }
    vector<vector<string>> out;
    for (auto& [key, group] : groups) out.push_back(std::move(group));
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * L) with the count key; O(n * L log L) with the sorted word as the key.
// * unordered_map has no hash for vector<int> or array<int, 26>. Either use a string as the key, as here, or a
//   map (a tree, which only needs operator<), or write your own hash.
// * A char counter holds up to 127, and words have at most 100 letters, so it cannot overflow here.
// * std::move(group) hands the strings over instead of copying every one of them.
// <<< HIDE
