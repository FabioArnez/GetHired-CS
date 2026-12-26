// alg53 · Interval List Intersections
#include "gym.hpp"

vector<vector<int>> interval_intersection(const vector<vector<int>>& first, const vector<vector<int>>& second) {
    vector<vector<int>> out;
    for (const auto& a : first)
        for (const auto& b : second)
            if (max(a[0], b[0]) <= min(a[1], b[1])) out.push_back({max(a[0], b[0]), min(a[1], b[1])});
    return out;
}
