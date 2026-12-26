// lpy06 · What Changed Between Two Price Lists?
//
// `new` is a keyword of C++, so the second list is called `now`. The order of the tuple: added, removed, changed.
#include "gym.hpp"

tuple<vector<string>, vector<string>, vector<string>> price_changes(const vector<pair<string, int>>& old,
                                                                    const vector<pair<string, int>>& now) {
    // >>> SOLUTION
    unordered_map<string, int> before(old.begin(), old.end());  // name -> price: every later question is one lookup
    unordered_map<string, int> after(now.begin(), now.end());
    vector<string> added, removed, changed;
    for (const auto& [name, price] : now) {
        auto it = before.find(name);
        if (it == before.end()) added.push_back(name);
        else if (it->second != price) changed.push_back(name);
    }
    for (const auto& [name, price] : old) {
        if (!after.contains(name)) removed.push_back(name);
    }
    for (auto* names : {&added, &removed, &changed}) sort(names->begin(), names->end());
    return {added, removed, changed};
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) on average to find the three groups, then O(k log k) to sort a group of k names. O(n + m) space.
// * A map can be built from any range of pairs: before(old.begin(), old.end()) is Python's dict(old).
// * C++ has no `-` or `&` for sets. set_difference and set_intersection exist, but they walk two sorted ranges. They
//   work with set and map, not with the unordered ones.
// * With map<string, int> in place of unordered_map the names come in order, and no sort is needed. Then every step
//   costs O(log n), so it is O((n + m) log(n + m)) in all.
// * for (auto* names : {&added, ...}) loops over pointers. A loop over {added, removed, changed} would sort copies.
// * before[name] would insert a missing name with the price 0. find and contains only ask.
// <<< HIDE
