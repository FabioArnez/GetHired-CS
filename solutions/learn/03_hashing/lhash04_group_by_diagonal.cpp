// lhash04 · Group Points by Diagonal
//
// A point is a `pair<int, int>`: `first` is the row and `second` is the column.
#include "gym.hpp"

vector<vector<pair<int, int>>> group_by_diagonal(const vector<pair<int, int>>& points) {
    // >>> SOLUTION
    unordered_map<int, vector<pair<int, int>>> groups;  // row - col -> points on that diagonal
    for (auto [r, c] : points) {
        groups[r - c].push_back({r, c});  // a step down-right adds 1 to both, so r - c stays the same
    }
    vector<vector<pair<int, int>>> result;
    for (auto& [key, group] : groups) result.push_back(std::move(group));
    return result;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * groups[key] creates an empty vector the first time a key is used, as a defaultdict(list) does.
// * The key is one int, so unordered_map works. A key of two parts, such as pair<int, int>, has no hash in the
//   standard library: use map (O(log n) per step), write a hash, or pack both parts into one long long.
// * std::move(group) hands the memory of each vector over to the result. Without it every group is copied: still
//   O(n), but twice the memory. The loop needs auto&: a const auto& cannot be moved from, and it copies silently.
// * The order of the groups is not defined, and the problem allows any.
// <<< HIDE
