// lgraph01 · Where One-Way Streets Lead
#include "gym.hpp"

vector<int> one_way_reach(int n, const vector<pair<int, int>>& streets, int start) {
    vector<vector<int>> adj(n);
    for (const auto& [u, v] : streets) adj[u].push_back(v);
    vector<int> seen = {start};  // a list, searched from the front for every street
    vector<int> stack = {start};
    while (!stack.empty()) {
        int node = stack.back();
        stack.pop_back();
        for (int nb : adj[node]) {
            if (ranges::find(seen, nb) == seen.end()) {
                seen.push_back(nb);
                stack.push_back(nb);
            }
        }
    }
    ranges::sort(seen);
    return seen;
}
