// alg47 · k-th Largest Element
#include "gym.hpp"

long long find_kth_largest(const vector<long long>& nums, int k) {
    vector<long long> rest = nums;
    for (int i = 1; i < k; ++i) {
        swap(*max_element(rest.begin(), rest.end()), rest.back());
        rest.pop_back();
    }
    return *max_element(rest.begin(), rest.end());
}
