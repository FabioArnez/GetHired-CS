// ltwo03 · Pairs a Fixed Distance Apart, Each Once
#include "gym.hpp"

vector<pair<int, int>> pairs_apart(const vector<int>& nums, int d) {
    vector<pair<int, int>> out;
    for (int i = 0; i < ssize(nums); ++i) {
        for (int j = i + 1; j < ssize(nums); ++j) {
            pair<int, int> found{nums[i], nums[j]};
            if (nums[j] - nums[i] == d && (out.empty() || out.back() != found)) out.push_back(found);
        }
    }
    return out;
}
