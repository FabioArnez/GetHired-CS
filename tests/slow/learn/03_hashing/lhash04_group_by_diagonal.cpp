// lhash04 · Group Points by Diagonal
#include "gym.hpp"

vector<vector<pair<int, int>>> group_by_diagonal(const vector<pair<int, int>>& points) {
    vector<vector<pair<int, int>>> groups;
    for (auto [r, c] : points) {
        auto same = [r, c](const auto& g) { return g[0].first - r == g[0].second - c; };
        auto it = find_if(groups.begin(), groups.end(), same);
        if (it == groups.end()) groups.push_back({{r, c}});
        else it->push_back({r, c});
    }
    return groups;
}
