// alg50 · Merge Intervals
#include "gym.hpp"

vector<vector<int>> merge(const vector<vector<int>>& intervals) {
    vector<pair<int, int>> merged;  // disjoint, in no particular order
    for (const auto& iv : intervals) {
        int start = iv[0], end = iv[1];
        for (size_t i = 0; i < merged.size();) {
            auto [s, e] = merged[i];
            if (s <= end && start <= e) {
                start = min(start, s);
                end = max(end, e);
                merged[i] = merged.back();
                merged.pop_back();
            } else {
                ++i;
            }
        }
        merged.push_back({start, end});
    }
    sort(merged.begin(), merged.end());
    vector<vector<int>> out;
    for (auto [s, e] : merged) out.push_back({s, e});
    return out;
}
