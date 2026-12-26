// lgraph07 · Tasks That Can Start Now
#include "gym.hpp"

vector<string> can_start(const unordered_map<string, vector<string>>& adj, const unordered_set<string>& finished) {
    vector<string> over(finished.begin(), finished.end());  // a list, searched from the front for every arrow
    auto is_finished = [&](const string& t) { return ranges::find(over, t) != over.end(); };
    unordered_map<string, int> waiting;
    for (const auto& [t, later] : adj)
        for (const string& nxt : later)
            if (!is_finished(t)) ++waiting[nxt];
    vector<string> ready;
    for (const auto& [t, later] : adj)
        if (waiting[t] == 0 && !is_finished(t)) ready.push_back(t);
    ranges::sort(ready);
    return ready;
}
