// alg64 · Combination Sum
#include "gym.hpp"

vector<vector<int>> combination_sum(const vector<int>& candidates, int target) {
    // >>> SOLUTION
    vector<int> cands = candidates;  // a copy of our own: sorting allows the early break below
    sort(cands.begin(), cands.end());
    vector<vector<int>> out;
    vector<int> path;
    function<void(int, int)> backtrack = [&](int start, int remaining) {
        if (remaining == 0) {
            out.push_back(path);
            return;
        }
        for (int i = start; i < ssize(cands); ++i) {
            if (cands[i] > remaining) break;  // prune: every later candidate is too large as well
            path.push_back(cands[i]);
            backtrack(i, remaining - cands[i]);  // i, not i + 1: the same candidate may be used again
            path.pop_back();
        }
    };
    backtrack(0, target);
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: proportional to the search tree, which is exponential in target / min(candidates) at worst. The depth,
// and so the extra space, is at most target / min(candidates).
// * [&] captures by reference, so all levels share one path and one out. With [=], push_back would not even compile:
//   captured copies are const.
// * Passing path by value to each call also works and needs no pop_back, but it copies the vector at every node.
// * When a function needs its own copy anyway, it can take the parameter by value and sort that. The caller may then
//   move a vector in, and nothing is copied.
// * ranges::sort(cands) is the C++20 way to write the sort.
// <<< HIDE
