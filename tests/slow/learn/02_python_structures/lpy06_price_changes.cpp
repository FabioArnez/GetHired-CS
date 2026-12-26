// lpy06 · What Changed Between Two Price Lists?
#include "gym.hpp"

tuple<vector<string>, vector<string>, vector<string>> price_changes(const vector<pair<string, int>>& old,
                                                                    const vector<pair<string, int>>& now) {
    auto search = [](const vector<pair<string, int>>& list, const string& name) {
        return find_if(list.begin(), list.end(), [&](const auto& entry) { return entry.first == name; });
    };
    vector<string> added, removed, changed;
    for (const auto& [name, price] : now) {
        auto it = search(old, name);
        if (it == old.end()) added.push_back(name);
        else if (it->second != price) changed.push_back(name);
    }
    for (const auto& [name, price] : old)
        if (search(now, name) == now.end()) removed.push_back(name);
    for (auto* names : {&added, &removed, &changed}) sort(names->begin(), names->end());
    return {added, removed, changed};
}
