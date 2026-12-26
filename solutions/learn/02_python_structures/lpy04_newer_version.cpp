// lpy04 · Which Version Is Newer?
//
// A string has no `split` here. Walk over the characters, or read the pieces with getline(stream, piece, '.') from an
// `istringstream`. `stoi(piece)` turns a piece into an int.
#include "gym.hpp"

int compare_versions(const string& a, const string& b) {
    // >>> SOLUTION
    auto numbers = [](const string& version) {
        vector<int> out{0};
        for (char c : version) {
            if (c == '.') out.push_back(0);                // the next number starts
            else out.back() = out.back() * 10 + (c - '0');  // one more digit; leading zeros change nothing
        }
        return out;
    };
    vector<int> xs = numbers(a), ys = numbers(b);
    size_t longest = max(xs.size(), ys.size());
    xs.resize(longest);  // the new elements are 0: a missing number counts as 0
    ys.resize(longest);
    if (xs < ys) return -1;  // vectors compare element by element from the left; the first difference decides
    if (xs > ys) return 1;
    return 0;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time and space: one pass over each text, then one comparison.
// * Vectors, pairs, tuples and strings all have < and compare from the left, as Python's lists do. [1, 2] < [1, 2, 0]
//   holds here too, so both must have the same length first.
// * resize(n) on a vector<int> fills with zeros. resize(n, x) fills with x.
// * In C++20 one comparison is enough: auto c = xs <=> ys; then c < 0, c > 0 or c == 0.
// * a = a.substr(dot + 1) after each number copies the rest every time: O(n^2). A string_view with remove_prefix cuts
//   off the front in O(1), because it only moves a pointer.
// <<< HIDE
