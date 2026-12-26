// alg72 · Word Break
#include "gym.hpp"

bool word_break(const string& s, const vector<string>& words) {
    // >>> SOLUTION
    unordered_set<string_view> vocab(words.begin(), words.end());  // views into words, which outlives the set
    size_t longest = 0;
    for (const string& w : words) longest = max(longest, w.size());

    string_view text = s;
    vector<bool> ok(s.size() + 1);  // ok[i]: the first i characters can be split into words
    ok[0] = true;                   // zero characters need zero pieces
    for (size_t i = 1; i <= s.size(); ++i)
        for (size_t len = 1; len <= min(i, longest) && !ok[i]; ++len)
            ok[i] = ok[i - len] && vocab.contains(text.substr(i - len, len));  // the last piece has len characters
    return ok.back();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * L) pieces are looked up, each hashed in O(L): O(n * L^2) character steps. O(n + words) space.
// * string::substr creates a new string each time. string_view::substr only changes a pointer and a length.
// * A string_view does not own its characters. It is safe here because s and words live longer than the set. A view of
//   a temporary string (string_view v = a + b) dangles at once.
// * With unordered_set<string>, find(string_view) needs a transparent hash (C++20). A set of views avoids that.
// * i - len is unsigned. The loop condition len <= i is what keeps it from wrapping around.
// * contains is C++20; before that, count(x) > 0 or find(x) != end().
// <<< HIDE
