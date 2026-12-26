// lintv04 · The First Slot Free for Both
#include "gym.hpp"

optional<vector<int>> first_common_slot(const vector<vector<int>>& free_a, const vector<vector<int>>& free_b, int d) {
    vector<pair<int, int>> others;
    for (const auto& b : free_b) others.push_back({b[0], b[1]});
    for (const auto& a : free_a)
        for (auto [start, end] : others) {  // every pair of slots
            int begin = max(a[0], start);
            if (min(a[1], end) - begin >= d) return vector{begin, begin + d};
        }
    return nullopt;
}
