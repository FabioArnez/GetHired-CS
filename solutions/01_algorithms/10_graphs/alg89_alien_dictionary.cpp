// alg89 · Alien Dictionary
#include "gym.hpp"

string alien_order(const vector<string>& words) {
    // >>> SOLUTION
    // Every letter that appears is a node, even if no rule mentions it. map keeps the letters in a fixed order.
    map<char, set<char>> after;  // after[x]: the letters that must come later than x
    map<char, int> missing;      // number of letters that must come first and are not in the order yet
    for (const string& word : words) {
        for (char ch : word) {
            after[ch];  // creates an empty set for a new letter
            missing[ch] = 0;
        }
    }

    // Only ADJACENT pairs are needed: the other constraints follow from them.
    for (size_t i = 1; i < words.size(); ++i) {
        const string &a = words[i - 1], &b = words[i];
        auto [p, q] = mismatch(a.begin(), a.end(), b.begin(), b.end());  // the first difference decides
        if (p != a.end() && q != b.end()) {
            if (after[*p].insert(*q).second) ++missing[*q];  // count a repeated rule only once
        } else if (p != a.end()) {
            return "";  // b is a proper prefix of a, but comes later: no order allows that
        }
    }

    // Kahn's algorithm: repeatedly take a letter that no remaining letter must precede.
    queue<char> ready;
    for (auto [ch, count] : missing)
        if (count == 0) ready.push(ch);
    string order;
    while (!ready.empty()) {
        char ch = ready.front();
        ready.pop();
        order += ch;
        for (char next : after[ch])
            if (--missing[next] == 0) ready.push(next);
    }
    return order.size() == after.size() ? order : "";  // letters on (or behind) a cycle are never ready
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(C + U) time for C characters and U letters (U <= 26, so the maps count as constant), O(U + rules)
//   space.
// * mismatch returns two iterators to the first difference. Pass both ends: the version with three arguments assumes
//   that the second word is at least as long, and reads past its end otherwise.
// * insert on a set returns pair<iterator, bool>; .second says whether the value is new.
// * after[ch] creates the empty entry. That is wanted here, and it is the usual surprise of operator[] elsewhere.
// * With letters a to z, arrays indexed by ch - 'a' replace the maps: bool after[26][26], int missing[26]. Faster and
//   without allocations, but you need a third array for "this letter appears".
// * char may be signed: for arbitrary bytes, convert to unsigned char before you use it as an index.
// <<< HIDE
