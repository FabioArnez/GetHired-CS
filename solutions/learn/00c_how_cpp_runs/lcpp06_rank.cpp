// lcpp06 · Rank by Points, Then by Name
#include "gym.hpp"

vector<string> rank(const vector<pair<string, int>>& results) {
    // >>> SOLUTION
    auto ordered = results;  // a copy: the caller's vector stays as it is
    sort(ordered.begin(), ordered.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;  // more points first
        return a.first < b.first;
    });
    vector<string> names;
    for (const auto& [name, points] : ordered) names.push_back(name);
    return names;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) comparisons, O(n) extra space.
// * Two equal pairs must compare as "not before". With >= in the first line, sort may read outside the vector.
// * Taking `results` by value instead of copying it by hand is just as good: the signature then shows the copy.
// * std also has a template named rank. An unqualified call to your own function still finds yours.
// <<< HIDE
