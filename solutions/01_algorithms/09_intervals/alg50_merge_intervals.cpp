// alg50 · Merge Intervals
#include "gym.hpp"

vector<vector<int>> merge(const vector<vector<int>>& intervals) {
    // >>> SOLUTION
    vector<vector<int>> sorted = intervals;  // a copy: the caller's vector keeps its order
    sort(sorted.begin(), sorted.end(), [](const auto& a, const auto& b) { return a[0] < b[0]; });
    vector<vector<int>> merged;
    for (const auto& iv : sorted) {
        if (!merged.empty() && iv[0] <= merged.back()[1]) {  // overlaps (or touches) the last merged interval
            merged.back()[1] = max(merged.back()[1], iv[1]);  // max: [1, 10] followed by [2, 3] must stay [1, 10]
        } else {
            merged.push_back(iv);
        }
    }
    return merged;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time for the sort, O(n) extra space.
// * The comparator must be a strict order: with <= instead of <, equal starts make sort undefined behaviour, and it
//   can really read outside the vector.
// * Write const auto& in the comparator and in the loop. Plain auto copies a vector, with an allocation, every time.
// * Taking the parameter by value is a good alternative: the function needs a copy anyway, and a caller that no
//   longer needs its vector can move it in.
// * vector<vector<int>> makes one allocation per interval. pair<int, int> or a small struct lies contiguously in
//   memory and sorts faster.
// * std::merge exists too (it joins two sorted ranges). With `using namespace std` the arguments tell them apart.
// <<< HIDE
