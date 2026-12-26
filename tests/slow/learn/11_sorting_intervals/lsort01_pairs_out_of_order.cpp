// lsort01 · Pairs Out of Order
#include "gym.hpp"

// Looks for the larger values of `left` again for every value of `right`.
pair<vector<int>, long long> merge_and_count(const vector<int>& left, const vector<int>& right) {
    vector<int> out(left.size() + right.size());
    merge(left.begin(), left.end(), right.begin(), right.end(), out.begin());
    long long count = 0;
    for (int y : right) count += count_if(left.begin(), left.end(), [&](int x) { return x > y; });
    return {out, count};
}
