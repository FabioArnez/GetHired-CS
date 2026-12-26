// alg05 · Top K Frequent Elements
#include "gym.hpp"

vector<int> top_k_frequent(const vector<int>& nums, int k) {
    vector<pair<int, int>> counts;  // (count, value), searched from the front for every number
    for (int x : nums) {
        auto it = find_if(counts.begin(), counts.end(), [&](const auto& p) { return p.second == x; });
        if (it == counts.end()) counts.push_back({1, x});
        else ++it->first;
    }
    sort(counts.rbegin(), counts.rend());
    vector<int> out;
    for (int i = 0; i < k; ++i) out.push_back(counts[i].second);
    return out;
}
