// lpy12 · Rank Every Value
#include "gym.hpp"

vector<int> ranks(const vector<int>& nums) {
    set<int> sorted(nums.begin(), nums.end());
    vector<int> distinct(sorted.begin(), sorted.end());
    vector<int> result;
    for (int x : nums) result.push_back(find(distinct.begin(), distinct.end(), x) - distinct.begin() + 1);
    return result;
}
