// lgraph08 · Earliest Finishing Times
#include "gym.hpp"

optional<unordered_map<string, int>> earliest_finish(const unordered_map<string, int>& duration,
                                                     const vector<pair<string, string>>& before) {
    int n = ssize(duration);
    vector<string> names;
    unordered_map<string, int> number;
    for (const auto& [t, days] : duration) {
        number[t] = ssize(names);
        names.push_back(t);
    }
    vector<vector<int>> adj(n);
    vector<int> indeg(n), start(n);
    for (const auto& [first, later] : before) {
        adj[number[first]].push_back(number[later]);
        ++indeg[number[later]];
    }
    unordered_map<string, int> finish;
    while (ssize(finish) < n) {
        int t = 0;
        while (t < n && indeg[t] != 0) ++t;  // no queue: look through all the tasks for a free one, every time
        if (t == n) return nullopt;
        indeg[t] = -1;
        int end = start[t] + duration.at(names[t]);
        finish[names[t]] = end;
        for (int next : adj[t]) {
            start[next] = max(start[next], end);
            --indeg[next];
        }
    }
    return finish;
}
