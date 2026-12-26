// alg74 · Edit Distance
//
// Two strings only (the Python version also takes lists of words). Characters are plain bytes.
#include "gym.hpp"

int edit_distance(const string& a, const string& b) {
    // >>> SOLUTION
    vector<int> row(b.size() + 1);  // row[j]: distance between the current prefix of a and b[:j]
    iota(row.begin(), row.end(), 0);
    for (size_t i = 1; i <= a.size(); ++i) {
        int diagonal = row[0];  // the value up and to the left, before it is overwritten
        row[0] = i;
        for (size_t j = 1; j <= b.size(); ++j) {
            int above = row[j];
            row[j] = a[i - 1] == b[j - 1] ? diagonal : 1 + min({diagonal, above, row[j - 1]});
            diagonal = above;
        }
    }
    return row.back();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(a) * len(b)) time, O(len(b)) space.
// * min takes two arguments, or a list in braces: min({x, y, z}).
// * The full table is vector<vector<int>> d(n + 1, vector<int>(m + 1)); write that first if you are unsure, then
//   reduce it to one row.
// * To accept words as well, make it a template: template <class Seq> int edit_distance(const Seq& a, const Seq& b).
// * iota fills a range with 0, 1, 2, ...
// <<< HIDE
