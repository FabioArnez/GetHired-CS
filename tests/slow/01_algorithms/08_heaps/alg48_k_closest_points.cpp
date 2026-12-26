// alg48 · k Closest Points to the Origin
#include "gym.hpp"

vector<vector<int>> k_closest(const vector<vector<int>>& points, int k) {
    auto closer = [](const vector<int>& p, const vector<int>& q) {
        return p[0] * p[0] + p[1] * p[1] < q[0] * q[0] + q[1] * q[1];
    };
    vector<vector<int>> rest = points, closest;
    for (int i = 0; i < k; ++i) {
        auto best = min_element(rest.begin(), rest.end(), closer);
        closest.push_back(*best);
        swap(*best, rest.back());
        rest.pop_back();
    }
    return closest;
}
