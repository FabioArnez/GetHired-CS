// alg71 · Longest Common Subsequence
#include "gym.hpp"

int lcs_length(const string& a, const string& b) {
    // >>> SOLUTION
    if (a.size() < b.size()) return lcs_length(b, a);  // b is the shorter one: the rows below are as short as possible
    vector<int> prev(b.size() + 1), cur(b.size() + 1);  // prev[j]: LCS length of the prefix of a so far and b[:j]
    for (char x : a) {
        for (size_t j = 1; j <= b.size(); ++j)
            cur[j] = x == b[j - 1] ? prev[j - 1] + 1           // use both last characters
                                   : max(prev[j], cur[j - 1]);  // leave out one of them
        swap(prev, cur);
    }
    return prev.back();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(a) * len(b)) time, O(min(len(a), len(b))) space.
// * swap of two vectors exchanges three pointers each, whatever their size. prev = cur would copy the whole row.
// * After the loop the last finished row is in prev, not in cur, because of the final swap.
// * The full table is vector<vector<int>> L(n + 1, vector<int>(m + 1)). You need it to give back the subsequence
//   itself. One flat vector of (n + 1) * (m + 1) values, indexed i * (m + 1) + j, is one allocation instead of n + 2.
// * int L[n + 1][m + 1] with sizes known only at run time is not standard C++, and it would lie on the stack.
// <<< HIDE
