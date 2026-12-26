// alg11 · 3Sum
#include "gym.hpp"

vector<vector<int>> three_sum(const vector<int>& nums) {
    vector<int> a = nums;
    sort(a.begin(), a.end());
    set<vector<int>> found;
    for (size_t i = 0; i < a.size(); ++i)
        for (size_t j = i + 1; j < a.size(); ++j)
            for (size_t k = j + 1; k < a.size(); ++k)
                if (a[i] + a[j] + a[k] == 0) found.insert({a[i], a[j], a[k]});
    return {found.begin(), found.end()};
}
