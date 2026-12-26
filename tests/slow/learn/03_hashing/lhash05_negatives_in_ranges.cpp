// lhash05 · How Many Negatives in Each Range
#include "gym.hpp"

vector<int> negatives_in_ranges(const vector<int>& nums, const vector<pair<int, int>>& questions) {
    vector<int> answers;
    for (auto [lo, hi] : questions) {
        int count = 0;
        for (int i = lo; i <= hi; ++i) count += nums[i] < 0;
        answers.push_back(count);
    }
    return answers;
}
